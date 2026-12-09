"""/api/payment/* dan webhook gateway."""
import io
import json

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import add_to_date, now_datetime

from donasionline import gateway
from donasionline.api.donation import by_public_id


def _method_json(m):
	return {"code": m.code, "name": m.method_name, "type": m.method_type, "feeFlat": m.fee_flat or 0, "feePercent": m.fee_percent or 0, "minAmount": m.min_amount or 0, "maxAmount": m.max_amount or 0, "iconUrl": m.icon_url}


@frappe.whitelist(allow_guest=True)
def methods():
	rows = frappe.get_all("Metode Pembayaran", {"enabled": 1}, ["*"], order_by="sort_order asc")
	if gateway.provider() == "pivot":  # Pivot hanya melayani QRIS dan VA bank
		rows = [m for m in rows if gateway.pivot_didukung(m.code)]
	if gateway.provider() == "xendit":  # tampilkan hanya yang benar-benar bisa dilayani Xendit
		rows = [m for m in rows if gateway.xendit_didukung(m.code)]
	out = [_method_json(m) for m in rows]
	if gateway.provider() == "pivot":  # minimum Pivot per jenis metode ikut menentukan batas yang tampil
		for x in out:
			x["minAmount"] = max(x["minAmount"], gateway.pivot_minimum(x["code"]))
	if gateway.provider() in ("xendit", "pivot"):  # QRIS universal: beri tahu donatur e-wallet apa saja yang bisa memindainya
		for x in out:
			if x["code"] == "qris":
				x["note"] = "Bisa dari GoPay, OVO, DANA, ShopeePay, atau m-banking"
	return {"methods": out}


@frappe.whitelist(allow_guest=True)
def instructions(code):
	if not frappe.db.exists("Metode Pembayaran", code):
		frappe.throw(_("Metode tidak ditemukan"), frappe.DoesNotExistError)
	m = frappe.get_doc("Metode Pembayaran", code)
	return [{"title": i.group_title, "steps": [s for s in (i.steps or "").split("\n") if s]} for i in m.instructions]


@frappe.whitelist(allow_guest=True)
def snap_config():
	"""Hanya kunci klien publik. JANGAN pernah mengirim server key."""
	return {"clientKey": gateway.client_key() if gateway.provider() == "midtrans" else "", "isProduction": gateway.midtrans_produksi()}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=60)
def create(donation_id, payment_method, **_ignored):
	d = by_public_id(donation_id)
	if d.status != "Pending":
		frappe.throw(_("Donasi tidak lagi menunggu pembayaran"), frappe.ValidationError)
	if not frappe.db.exists("Metode Pembayaran", payment_method):
		frappe.throw(_("Metode pembayaran tidak dikenal"), frappe.ValidationError)
	m = frappe.get_doc("Metode Pembayaran", payment_method)
	if not m.enabled:
		frappe.throw(_("Metode pembayaran nonaktif"), frappe.ValidationError)
	if gateway.provider() == "xendit" and not gateway.xendit_didukung(m.code):
		frappe.throw(_("Metode ini tidak tersedia. Pilih QRIS, Virtual Account, atau ShopeePay."), frappe.ValidationError)
	if d.amount < (m.min_amount or 0) or (m.max_amount and d.amount > m.max_amount):
		frappe.throw(_("Nominal di luar batas metode ini"), frappe.ValidationError)
	existing = frappe.db.get_value("Permintaan Pembayaran", {"donation": d.name, "payment_method": m.name, "status": "pending"})
	if existing:  # idempoten: ulangi permintaan -> pembayaran sama
		pr = frappe.get_doc("Permintaan Pembayaran", existing)
	else:
		oid = d.gateway_order_id + "-" + frappe.generate_hash(length=4)
		data = gateway.charge(oid, m, d.amount, {"name": d.donor_name, "phone": d.donor_phone}, d)
		rinci = data.pop("_rincian", None)
		if rinci:  # Pivot: simpan total yang harus dibayar + rincian split pada donasi
			frappe.db.set_value("Donation", d.name, {"total_bayar": rinci["total"], "biaya_layanan": rinci["biaya_donor"], "split_amount": rinci["split"]})
		pr = frappe.get_doc({"doctype": "Permintaan Pembayaran", "donation": d.name, "order_id": oid, "payment_method": m.name, "status": "pending", "expires_at": d.expired_at, **data}).insert(ignore_permissions=True)
		frappe.db.set_value("Donation", d.name, {"payment_method": m.name, "gateway": "Midtrans" if data.get("gateway") == "midtrans" else "Lainnya"})  # akun clearing jurnal (Xendit/Pivot -> Lainnya)
	total = frappe.db.get_value("Donation", d.name, "total_bayar") or d.amount
	return {"totalBayar": total, "biayaLayanan": frappe.db.get_value("Donation", d.name, "biaya_layanan") or 0, "orderId": pr.order_id, "qrString": pr.qr_string, "qrImageUrl": pr.qr_code_url, "expiresAt": pr.expires_at, "vaNumber": pr.va_number, "redirectUrl": pr.redirect_url}


@frappe.whitelist(allow_guest=True)
def qr_png(id):
	d = by_public_id(id)
	pr = frappe.db.get_value("Permintaan Pembayaran", {"donation": d.name, "qr_string": ["is", "set"]}, "qr_string")
	if not pr:
		frappe.throw(_("QR tidak tersedia"), frappe.DoesNotExistError)
	try:
		import pyqrcode  # frappe menyertakan pyqrcode
		buf = io.BytesIO()
		pyqrcode.create(pr).png(buf, scale=6)
		frappe.local.response.filename = f"qris-{id}.png"
		frappe.local.response.filecontent = buf.getvalue()
		frappe.local.response.type = "download"
	except ImportError:
		frappe.throw(_("Pembuat QR tidak tersedia"))


STATUS_MAP = gateway.STATUS_MAP


@frappe.whitelist(allow_guest=True, methods=["POST"])
def webhook(order_id=None, status_code=None, gross_amount=None, signature_key=None, transaction_status=None, **_ignored):
	"""Notifikasi gateway: tanda tangan WAJIB valid; tanpa server key terkonfigurasi semua ditolak. Idempoten."""
	key = gateway.server_key()
	if not key:
		frappe.throw(_("Webhook tidak dikonfigurasi"), frappe.PermissionError)
	expected = gateway.signature(order_id, status_code, gross_amount, key)
	import secrets
	if not signature_key or not secrets.compare_digest(expected, str(signature_key)):
		frappe.throw(_("Tanda tangan tidak valid"), frappe.PermissionError)
	pr_name = frappe.db.get_value("Permintaan Pembayaran", {"order_id": order_id})
	if not pr_name:
		# tanda tangan sah tapi order tak dikenal (mis. "Test notification URL" Midtrans): jawab 200 agar tidak diulang terus
		return {"ok": True, "ignored": True}
	pr = frappe.get_doc("Permintaan Pembayaran", pr_name)
	new = STATUS_MAP.get(transaction_status)
	if not new:
		return {"ok": True, "ignored": True}
	return {"ok": True, **_apply_status(pr, new, gross_amount)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def webhook_xendit(external_id=None, status=None, amount=None, **_ignored):
	"""Notifikasi invoice Xendit. Xendit tidak menandatangani isi: keaslian dicek dari header x-callback-token (token dashboard); tanpa token
	terkonfigurasi semua ditolak. Status juga diverifikasi ulang ke API Xendit (kunci server) sebelum dipercaya. Idempoten."""
	import secrets

	token = gateway.xendit_token()
	if not token:
		frappe.throw(_("Webhook tidak dikonfigurasi"), frappe.PermissionError)
	kirim = frappe.get_request_header("x-callback-token") or ""
	if not secrets.compare_digest(token, kirim):
		frappe.throw(_("Token tidak valid"), frappe.PermissionError)
	pr_name = frappe.db.get_value("Permintaan Pembayaran", {"order_id": external_id}) if external_id else None
	if not pr_name:
		return {"ok": True, "ignored": True}  # mis. uji webhook dari dashboard: jawab 200 agar tidak diulang
	new = gateway.XENDIT_STATUS.get(str(status or "").upper())
	if not new:
		return {"ok": True, "ignored": True}
	pr = frappe.get_doc("Permintaan Pembayaran", pr_name)
	if new == "paid":  # jangan menandai lunas hanya dari isi webhook: konfirmasi ke Xendit
		res = gateway.fetch_status(external_id, "xendit")
		if not res or res[0] != "paid":
			return {"ok": True, "ignored": True}
		amount = res[1]
		fee = res[2] if len(res) > 2 else None
	return {"ok": True, **_apply_status(pr, new, amount, fee if new == "paid" else None)}


def _apply_status(pr, new, gross_amount=None, fee=None):
	"""Status hanya boleh maju: pending -> paid|failed|expired; paid final. `fee` = fee gateway yang dipotong (bila penyedia memberitahu)."""
	d = frappe.get_doc("Donation", pr.donation)
	if gross_amount is not None and float(gross_amount) != float(d.total_bayar or d.amount):
		frappe.throw(_("Jumlah tidak cocok"), frappe.ValidationError)
	if pr.status == "paid":
		return {"status": "paid", "noop": True}
	frappe.db.set_value("Permintaan Pembayaran", pr.name, "status", new)
	if new == "paid":
		d.reload()
		if fee:
			d.db_set("fee", fee)  # dipakai E4 (beban fee) pada mark_paid
		d.mark_paid()
	elif d.status == "Pending":
		st = "Failed" if new == "failed" else "Expired"
		frappe.db.set_value("Donation", d.name, "status", st)
		from donasionline import notifikasi

		notifikasi.aman(notifikasi.transaksi, d, st)
	return {"status": new}


def simulasi_diizinkan():
	"""Tidak pernah di mode produksi (penyedia aktif: Midtrans produksi / kunci Xendit xnd_production_)."""
	return not gateway.produksi()


def simulasikan(d):
	"""Tandai donasi Pending sebagai lunas TANPA uang masuk, lewat jalur pembayaran biasa, dengan penanda is_simulasi."""
	frappe.only_for(["System Manager", "Petugas Donasi"])
	if not simulasi_diizinkan():
		frappe.throw(_("Simulasi tidak tersedia di mode produksi"), frappe.ValidationError)
	if frappe.db.get_value("Donation", d.name, "status", for_update=True) != "Pending":
		frappe.throw(_("Hanya donasi yang menunggu pembayaran yang bisa disimulasikan"), frappe.ValidationError)
	d.db_set("is_simulasi", 1)  # sebelum mark_paid, agar jurnalnya ikut bertanda
	pr_name = frappe.db.get_value("Permintaan Pembayaran", {"donation": d.name, "status": "pending"}, order_by="creation desc")
	if pr_name:
		return _apply_status(frappe.get_doc("Permintaan Pembayaran", pr_name), "paid")
	d.reload()
	d.mark_paid()
	return {"status": "paid"}


@frappe.whitelist(methods=["POST"])
def simulate_paid(donation_id):
	"""Versi API dari tombol Simulasikan Lunas (memakai id publik donasi)."""
	frappe.only_for(["System Manager", "Petugas Donasi"])
	return simulasikan(by_public_id(donation_id))
