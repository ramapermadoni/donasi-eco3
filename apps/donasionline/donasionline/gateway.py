"""Adapter gateway pembayaran. Admin memilih penyedia di Pengaturan Donasi > Pembayaran: Simulator, Midtrans, atau Xendit.
Pengaturan kosong = perilaku lama (Midtrans bila site_config midtrans_enabled=1 dan kuncinya ada, selain itu Simulator).
Kunci: field Password Pengaturan Donasi; Midtrans juga boleh dari site_config (midtrans_server_key) sebagai cadangan.
Midtrans (Core API + Snap) dan Xendit (Invoice) ditulis dari dokumentasi dan diuji dengan respons tiruan; BELUM dicoba ke sandbox nyata (tunggu kunci).

Aturan: kunci server tidak pernah dikirim ke klien dan tidak masuk log/pesan galat; klien hanya clientKey publik (Midtrans).
"""
import hashlib
import secrets

import frappe
from frappe import _


def _ps():
	return frappe.get_cached_doc("Pengaturan Donasi")


def _pw(field):
	try:
		return _ps().get_password(field, raise_exception=False) or None
	except Exception:
		return None


def server_key():
	"""Server key Midtrans: Pengaturan Donasi dulu, lalu site_config."""
	return _pw("midtrans_server_key") or frappe.local.conf.get("midtrans_server_key")


def client_key():
	return _ps().get("midtrans_client_key") or frappe.local.conf.get("midtrans_client_key") or ""


def midtrans_produksi():
	return bool(_ps().get("midtrans_production") or frappe.local.conf.get("midtrans_production"))


def xendit_key():
	return _pw("xendit_secret_key")


def xendit_token():
	return _pw("xendit_callback_token")


def provider():
	"""'simulator' | 'midtrans' | 'xendit'. Pilihan eksplisit di Pengaturan Donasi menang; kosong = ikut site_config (perilaku lama)."""
	sel = (_ps().get("payment_gateway") or "").lower()
	if sel in ("simulator", "midtrans", "xendit"):
		return sel
	return "midtrans" if frappe.local.conf.get("midtrans_enabled") and server_key() else "simulator"


def produksi():
	"""True bila penyedia aktif berada di mode produksi (simulasi lunas dilarang)."""
	if provider() == "xendit":
		return (xendit_key() or "").startswith("xnd_production")
	return midtrans_produksi()


def signature(order_id, status_code, gross_amount, key):
	return hashlib.sha512(f"{order_id}{status_code}{gross_amount}{key}".encode()).hexdigest()


SANDBOX = {"core": "https://api.sandbox.midtrans.com", "snap": "https://app.sandbox.midtrans.com"}
PRODUCTION = {"core": "https://api.midtrans.com", "snap": "https://app.midtrans.com"}
TIMEOUT = 15
EXPIRY_MIN = 24 * 60  # = Donation.expired_at (24 jam)
CORE_BANK = {"bni_va": "bni", "bri_va": "bri", "permata_va": "permata", "bsi_va": "bsi", "cimb_va": "cimb"}  # bank_transfer Core API
SNAP_ONLY = {"gopay": ["gopay"], "shopeepay": ["shopeepay"]}  # None = semua metode Snap
STATUS_MAP = {"settlement": "paid", "capture": "paid", "expire": "expired", "cancel": "failed", "deny": "failed", "failure": "failed"}


class GatewayError(Exception):
	pass


def enabled():
	"""Midtrans aktif (penyedia terpilih dan kuncinya ada)."""
	return provider() == "midtrans" and bool(server_key())


def _urls():
	return PRODUCTION if midtrans_produksi() else SANDBOX


def _call(method, url, body=None):
	import requests

	r = requests.request(method, url, json=body, auth=(server_key(), ""), headers={"Accept": "application/json"}, timeout=TIMEOUT)
	try:
		j = r.json()
	except ValueError:
		raise GatewayError(f"respons bukan JSON (HTTP {r.status_code})")
	if r.status_code >= 500 or str(j.get("status_code", r.status_code)) not in ("200", "201", "407"):
		raise GatewayError(f"Midtrans {j.get('status_code', r.status_code)}: {str(j.get('status_message', ''))[:120]}")
	return j


def _customer(donor):
	d = donor or {}
	return {k: v for k, v in {"first_name": (d.get("name") or "")[:50] or None, "phone": d.get("phone")}.items() if v}


def charge(order_id, method, amount, donor=None):
	"""Kembalikan field Permintaan Pembayaran sesuai penyedia terpilih (Xendit, Midtrans, atau simulator)."""
	if provider() == "xendit":
		return _charge_xendit(order_id, method, int(amount), donor)
	if enabled():
		return _charge_midtrans(order_id, method, int(amount), donor)
	typ = method.method_type
	out = {"gateway": "simulator", "simulated": 1, "payment_type": typ}
	if typ == "qris":
		qr = f"00020101SIMULATOR{order_id}"
		out.update(qr_string=qr, qr_code_url=f"/api/method/donasionline.api.payment.qr_png?id={order_id.rsplit('-', 1)[0]}")
	elif typ == "virtual_account":
		out.update(va_bank=method.code.replace("_va", ""), va_number="9999" + "".join(secrets.choice("0123456789") for _ in range(12)))
	else:
		out.update(redirect_url=f"/simulator/{order_id}")
	return out


def _charge_midtrans(order_id, method, amount, donor):
	u = _urls()
	tx = {"order_id": order_id, "gross_amount": amount}
	base = {"transaction_details": tx, "customer_details": _customer(donor)}
	# samakan kedaluwarsa Midtrans dengan Donation (24 jam); bawaan Midtrans untuk QRIS hanya 15 menit
	core_exp = {"custom_expiry": {"expiry_duration": EXPIRY_MIN, "unit": "minute"}}
	snap_exp = {"expiry": {"duration": EXPIRY_MIN, "unit": "minutes"}}
	out = {"gateway": "midtrans", "simulated": 0, "payment_type": method.method_type}
	try:
		if method.code == "qris":
			j = _call("POST", u["core"] + "/v2/charge", {**base, **core_exp, "payment_type": "qris", "qris": {"acquirer": "gopay"}})
			url = next((a.get("url") for a in j.get("actions", []) if a.get("name") == "generate-qr-code"), None)
			out.update(qr_string=j.get("qr_string"), qr_code_url=url)
		elif method.code in ("other_va", "mandiri_va", "mandiri_bill"):  # Mandiri Bill (echannel): kode perusahaan + kode bayar, tanpa halaman Midtrans
			j = _call("POST", u["core"] + "/v2/charge", {**base, **core_exp, "payment_type": "echannel", "echannel": {"bill_info1": "Donasi", "bill_info2": order_id[:18]}})
			out.update(va_bank="mandiri", va_number=j.get("bill_key"))
		elif method.code in CORE_BANK:
			bank = CORE_BANK[method.code]
			j = _call("POST", u["core"] + "/v2/charge", {**base, **core_exp, "payment_type": "bank_transfer", "bank_transfer": {"bank": bank}})
			va = (j.get("va_numbers") or [{}])[0].get("va_number") or j.get("permata_va_number")
			out.update(va_bank=bank, va_number=va)
		else:
			snap = {**base, **snap_exp}
			if SNAP_ONLY.get(method.code):
				snap["enabled_payments"] = SNAP_ONLY[method.code]
			j = _call("POST", u["snap"] + "/snap/v1/transactions", snap)
			out.update(snap_token=j.get("token"), redirect_url=j.get("redirect_url"))
	except (GatewayError, OSError) as e:
		frappe.logger("donasionline").error("Midtrans charge gagal (%s): %s", method.code, type(e).__name__ + ": " + str(e)[:150])
		frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	out["raw_response"] = frappe.as_json({k: v for k, v in j.items() if k not in ("signature_key",)})[:4000]
	if not (out.get("va_number") or out.get("qr_string") or out.get("snap_token")):
		frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	return out


# --- Xendit (Invoice API v2: halaman bayar Xendit; pembayar memilih/diarahkan ke metode di sana) ---------------------------
XENDIT_API = "https://api.xendit.co"
XENDIT_STATUS = {"PAID": "paid", "SETTLED": "paid", "EXPIRED": "expired"}
# kode Metode Pembayaran -> kanal invoice Xendit. Tanpa pemetaan (mis. gopay) = semua kanal ditampilkan.
XENDIT_CHANNEL = {"qris": ["QRIS"], "bni_va": ["BNI"], "bri_va": ["BRI"], "permata_va": ["PERMATA"], "bsi_va": ["BSI"], "mandiri_va": ["MANDIRI"], "shopeepay": ["SHOPEEPAY"]}


def _xcall(method, path, body=None, params=None):
	import requests

	r = requests.request(method, XENDIT_API + path, json=body, params=params, auth=(xendit_key() or "", ""), headers={"Accept": "application/json"}, timeout=TIMEOUT)
	try:
		j = r.json()
	except ValueError:
		raise GatewayError(f"respons bukan JSON (HTTP {r.status_code})")
	if r.status_code >= 400:
		j = j if isinstance(j, dict) else {}
		raise GatewayError(f"Xendit {r.status_code}: {str(j.get('error_code', ''))[:40]} {str(j.get('message', ''))[:100]}")
	return j


def _charge_xendit(order_id, method, amount, donor):
	if not xendit_key():
		frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	body = {"external_id": order_id, "amount": amount, "currency": "IDR", "description": "Donasi", "invoice_duration": EXPIRY_MIN * 60}
	url = frappe.utils.get_url(f"/donasi/{order_id.rsplit('-', 1)[0]}")
	if url.startswith("https://"):  # Xendit menolak URL pengalihan non-https
		body["success_redirect_url"] = url
	kanal = XENDIT_CHANNEL.get(method.code)
	try:
		try:
			j = _xcall("POST", "/v2/invoices", {**body, **({"payment_methods": kanal} if kanal else {})})
		except GatewayError as e:
			if not kanal or " 400" not in str(e):
				raise
			j = _xcall("POST", "/v2/invoices", body)  # kanal ditolak akun ini: tampilkan semua kanal
	except (GatewayError, OSError) as e:
		frappe.logger("donasionline").error("Xendit charge gagal (%s): %s", method.code, type(e).__name__ + ": " + str(e)[:150])
		frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	if not j.get("invoice_url"):
		frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	return {"gateway": "xendit", "simulated": 0, "payment_type": "redirect", "redirect_url": j["invoice_url"], "raw_response": frappe.as_json({k: j.get(k) for k in ("id", "status", "expiry_date", "invoice_url")})[:4000]}


def fetch_status(order_id, gateway=None):
	"""Status transaksi dari penyedia (terautentikasi kunci server, jadi dipercaya). `gateway` = penyedia permintaan itu ('midtrans'/'xendit').
	Kembalikan (status_internal|None, jumlah) atau None."""
	if (gateway or provider()) == "xendit":
		if not xendit_key():
			return None
		try:
			rows = _xcall("GET", "/v2/invoices", params={"external_id": order_id})
		except (GatewayError, OSError):
			return None
		j = rows[0] if isinstance(rows, list) and rows else None
		if not j:
			return None
		return XENDIT_STATUS.get(str(j.get("status", "")).upper()), j.get("amount")
	if not enabled():
		return None
	try:
		j = _call("GET", _urls()["core"] + f"/v2/{order_id}/status")
	except (GatewayError, OSError):
		return None
	return STATUS_MAP.get(j.get("transaction_status")), j.get("gross_amount")
