"""Adapter gateway pembayaran. Admin memilih penyedia di Pengaturan Donasi > Pembayaran: Simulator, Midtrans, Xendit, atau Pivot.
Pengaturan kosong = perilaku lama (Midtrans bila site_config midtrans_enabled=1 dan kuncinya ada, selain itu Simulator).
Kunci: field Password Pengaturan Donasi; Midtrans juga boleh dari site_config (midtrans_server_key) sebagai cadangan.
Midtrans (Core API + Snap), Xendit (Invoice) dan Pivot (QRIS/VA + split) diuji dengan respons tiruan; Xendit sudah dicoba membuat invoice di sandbox, Midtrans pernah di sandbox, Pivot BELUM dicoba ke API nyata (tunggu kunci). Pivot mengacu ke implementasi yang berjalan di proyek erp-dtinsani.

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
	"""'simulator' | 'midtrans' | 'xendit' | 'pivot'. Pilihan eksplisit di Pengaturan Donasi menang; kosong = ikut site_config (perilaku lama)."""
	sel = (_ps().get("payment_gateway") or "").lower()
	if sel in ("simulator", "midtrans", "xendit", "pivot"):
		return sel
	return "midtrans" if frappe.local.conf.get("midtrans_enabled") and server_key() else "simulator"


def produksi():
	"""True bila penyedia aktif berada di mode produksi (simulasi lunas dilarang)."""
	if provider() == "xendit":
		return (xendit_key() or "").startswith("xnd_production")
	if provider() == "pivot":
		return (_ps().get("pivot_environment") or "Staging") == "Production"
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


def charge(order_id, method, amount, donor=None, don=None):
	"""Kembalikan field Permintaan Pembayaran sesuai penyedia terpilih (Pivot, Xendit, Midtrans, atau simulator).
	`don` (doc Donation) hanya dipakai Pivot: ia menentukan siapa menanggung biaya dan menyimpan rincian split."""
	if provider() == "pivot":
		return _charge_pivot(order_id, method, int(amount), donor, don)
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


# --- Pivot (QRIS / Virtual Account, split ke akun perusahaan) --------------------------------------------------------------
PIVOT_API = {"prod": "https://api.pivot-payment.com", "stg": "https://api-stg.pivot-payment.com"}
PIVOT_CHANNEL = {"bni_va": "BNI", "bri_va": "BRI", "permata_va": "Permata", "bsi_va": "BSI", "cimb_va": "CIMB", "mandiri_va": "Mandiri", "bca_va": "BCA"}
PIVOT_STATUS = {"PAID": "paid", "EXPIRED": "expired", "CANCELLED": "failed", "FAILED": "failed"}  # REQUIRE_ACTION/PENDING/PROCESSING = belum final


def pivot_kanal_dibuka():
	return [x.strip().lower() for x in str(_pf("pivot_va_channels", "BCA,BNI,BRI,BSI,CIMB,Mandiri,Permata")).split(",") if x.strip()]


def pivot_didukung(code):
	"""Metode Pembayaran yang bisa dilayani Pivot: QRIS dan VA bank yang dikenal DAN dibuka di pengaturan (bukan e-wallet/Snap).
	Bank yang tidak dibuka (mis. belum aktif di akun Pivot) tidak tampil ke donatur."""
	return code == "qris" or (code in PIVOT_CHANNEL and PIVOT_CHANNEL[code].lower() in pivot_kanal_dibuka())


_BOLEH_NOL = ("margin_minimum", "platform_fee_flat", "platform_fee_percent")


def _pf(field, bawaan):
	"""Nilai pengaturan Pivot; kosong atau 0 (belum pernah disimpan) -> bawaan, kecuali field yang memang boleh 0."""
	v = _ps().get(field)
	if v in (None, "") or (not v and field not in _BOLEH_NOL):
		return bawaan
	return v


def pivot_minimum(kode_metode):
	return int(float(_pf("pivot_min_qris", 1000))) if kode_metode == "qris" else int(float(_pf("pivot_min_va", 10000)))


def pivot_biaya(nominal, kode_metode, donor_menanggung):
	"""Hitung rincian biaya Pivot. Kembalikan dict: total (dibayar donor), split (diterima akun perusahaan), biaya_donor, fee_pivot, money_movement, perusahaan_bersih.

	Fee Pivot dipotong dari akun utama (perusahaan), bukan dari lembaga, jadi nilai split harus menutupinya (+ money movement fee atas nilai split).
	- Lembaga menanggung: donor bayar `nominal`; split = (fee_pivot + biaya_platform) / (1 - mm%) agar bersih perusahaan = biaya_platform; lembaga menerima nominal - split.
	- Donor menanggung: lembaga menerima `nominal` utuh; biaya layanan = kelipatan terkecil yang membuat bersih perusahaan >= margin_minimum + biaya_platform."""
	import math

	nominal = int(nominal)
	persen = float(_pf("pivot_fee_qris_percent", 0.7)) / 100.0 if kode_metode == "qris" else 0.0
	if kode_metode == "qris":
		tetap = 0
	else:
		ch = PIVOT_CHANNEL.get(kode_metode, "")
		khusus = [x.strip().lower() for x in str(_pf("pivot_va_special_channels", "BCA,BSI")).split(",") if x.strip()]
		tetap = int(float(_pf("pivot_fee_va_special", 3250))) if ch.lower() in khusus else int(float(_pf("pivot_fee_va_flat", 3000)))
	mmp = float(_pf("pivot_money_movement_percent", 0.5)) / 100.0
	platform = int(float(_pf("platform_fee_flat", 0))) + int(round(nominal * float(_pf("platform_fee_percent", 0)) / 100.0))

	def fee(total):
		return max(int(round(total * persen)), tetap)

	if not donor_menanggung:
		f = fee(nominal)
		split = int(math.ceil((f + platform) / (1 - mmp))) if mmp < 1 else f + platform
		mm = int(split * mmp + 0.5)
		return {"total": nominal, "split": split, "biaya_donor": 0, "fee_pivot": f, "money_movement": mm, "perusahaan_bersih": split - mm - f}
	langkah = int(float(_pf("biaya_kelipatan", 1000))) or 1000
	margin = int(float(_pf("margin_minimum", 0)))
	b = langkah
	for _ in range(400):
		f = fee(nominal + b)
		mm = int(b * mmp + 0.5)
		if b - mm - f >= margin + platform:
			break
		b += langkah
	return {"total": nominal + b, "split": b, "biaya_donor": b, "fee_pivot": f, "money_movement": mm, "perusahaan_bersih": b - mm - f}


def pivot_donor_menanggung(don):
	mode = _pf("fee_penanggung", "Lembaga")
	return mode == "Donor" or (mode == "Donor memilih" and bool(don and don.get("tanggung_biaya")))


def _pivot_base():
	return PIVOT_API["prod"] if (_ps().get("pivot_environment") or "Staging") == "Production" else PIVOT_API["stg"]


def _pcall(method, path, token=None, body=None):
	import requests

	h = {"Accept": "application/json"}
	if token:
		h["Authorization"] = "Bearer " + token
	r = requests.request(method, _pivot_base() + path, json=body, headers=h, timeout=TIMEOUT)
	try:
		j = r.json()
	except ValueError:
		raise GatewayError(f"respons bukan JSON (HTTP {r.status_code})")
	if r.status_code >= 400 or (isinstance(j, dict) and j.get("code") not in (None, "00")):
		j = j if isinstance(j, dict) else {}
		rinci = j.get("errors") or j.get("details") or j.get("data")
		raise GatewayError(f"Pivot {r.status_code}/{str(j.get('code', ''))[:40]}: {str(j.get('message', ''))[:200]}" + (f" | {str(rinci)[:300]}" if rinci else ""))
	return j


def _pivot_token():
	import requests

	cid, secret = _ps().get("pivot_client_id"), _pw("pivot_client_secret")
	if not cid or not secret:
		raise GatewayError("kredensial Pivot belum lengkap")
	r = requests.post(_pivot_base() + "/v1/access-token", json={"grantType": "client_credentials"}, headers={"X-MERCHANT-ID": cid, "X-MERCHANT-SECRET": secret, "Content-Type": "application/json"}, timeout=TIMEOUT)
	try:
		j = r.json()
	except ValueError:
		raise GatewayError(f"respons bukan JSON (HTTP {r.status_code})")
	tok = (j or {}).get("accessToken") or ((j or {}).get("data") or {}).get("accessToken")
	if r.status_code >= 400 or not tok:
		raise GatewayError(f"Pivot token {r.status_code}")
	return tok


def _charge_pivot(order_id, method, amount, donor, don):
	gagal = lambda: frappe.throw(_("Pembayaran belum bisa dibuat. Coba lagi atau pilih metode lain."), frappe.ValidationError)
	if not pivot_didukung(method.code):
		frappe.throw(_("Metode ini tidak tersedia. Pilih QRIS atau Virtual Account."), frappe.ValidationError)
	va = method.code != "qris"
	kanal = PIVOT_CHANNEL.get(method.code)
	if va and kanal.lower() not in pivot_kanal_dibuka():
		frappe.throw(_("Bank ini sedang tidak tersedia."), frappe.ValidationError)
	rinci = pivot_biaya(amount, method.code, pivot_donor_menanggung(don))
	total, split = rinci["total"], rinci["split"]
	minimum = pivot_minimum(method.code)
	if total < minimum:
		frappe.throw(_("Nominal di bawah minimum metode ini (Rp{0}).").format(f"{minimum:,}".replace(",", ".")), frappe.ValidationError)
	if split >= total:
		frappe.throw(_("Nominal terlalu kecil untuk metode ini. Naikkan nominal atau pilih metode lain."), frappe.ValidationError)
	ps = _ps()
	situs = frappe.utils.get_url().rstrip("/")
	pub = order_id.rsplit("-", 1)[0]
	d = donor or {}
	body = {
		"clientReferenceId": order_id, "amount": {"value": total, "currency": "IDR"}, "paymentType": "SINGLE", "mode": "API", "autoConfirm": True,
		"paymentMethod": {"type": "VIRTUAL_ACCOUNT" if va else "QR"},
		"redirectUrl": {"successReturnUrl": f"{situs}/donasi/{pub}", "failureReturnUrl": f"{situs}/donasi/{pub}", "expirationReturnUrl": f"{situs}/donasi/{pub}"},
		"customer": {"givenName": (d.get("name") or "Donatur")[:50], "surname": "-", "email": ps.get("org_email") or "donatur@example.com"},
		"orderInformation": {"productDetails": [{"type": "SERVICE", "category": "DONATION", "name": "Donasi", "quantity": 1, "price": {"value": total, "currency": "IDR"}}]},
	}
	if va:
		hari = int(float(_pf("pivot_va_expiry_days", 1))) or 1
		body["paymentMethodOptions"] = {"virtualAccount": {"channel": kanal, "virtualAccountName": (ps.get("pivot_va_name") or ps.get("org_name") or "Donasi")[:30],
			"expiryAt": frappe.utils.add_days(frappe.utils.nowdate(), hari) + "T23:59:59Z"}}
	mid = (ps.get("pivot_split_merchant_id") or "").strip()
	if mid and split > 0:
		body["splitRoutingConfigurations"] = [{"merchantId": mid, "type": "FIXED", "currency": "IDR", "fixedAmount": split, "remarks": "Biaya layanan platform + fee Pivot"}]
	try:
		tok = _pivot_token()
		j = _pcall("POST", "/v2/payments", tok, body)
	except (GatewayError, OSError) as e:
		frappe.logger("donasionline").error("Pivot charge gagal (%s): %s", method.code, type(e).__name__ + ": " + str(e)[:150])
		gagal()
	data = j.get("data") or {}
	cd = (data.get("chargeDetails") or [{}])[0]
	out = {"gateway": "pivot", "simulated": 0, "payment_type": "virtual_account" if va else "qris", "raw_response": frappe.as_json({"id": data.get("id"), "status": data.get("status")})[:4000]}
	if va:
		v = cd.get("virtualAccount") or {}
		out.update(va_bank=(v.get("channel") or kanal).lower(), va_number=v.get("virtualAccountNumber"))
	else:
		q = cd.get("qr") or {}
		out.update(qr_string=q.get("qrContent"), qr_code_url=q.get("qrUrl") or f"/api/method/donasionline.api.payment.qr_png?id={pub}")
	if not (out.get("va_number") or out.get("qr_string")) or not data.get("id"):
		gagal()
	out["_rincian"] = rinci
	return out


# --- Xendit (Invoice API v2: halaman bayar Xendit; pembayar memilih/diarahkan ke metode di sana) ---------------------------
XENDIT_API = "https://api.xendit.co"
XENDIT_STATUS = {"PAID": "paid", "SETTLED": "paid", "EXPIRED": "expired"}
# kode Metode Pembayaran -> kanal invoice Xendit. Tanpa pemetaan (mis. gopay) = semua kanal ditampilkan.
XENDIT_CHANNEL = {"qris": ["QRIS"], "bni_va": ["BNI"], "bri_va": ["BRI"], "permata_va": ["PERMATA"], "bsi_va": ["BSI"], "mandiri_va": ["MANDIRI"], "other_va": ["MANDIRI"], "shopeepay": ["SHOPEEPAY"]}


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


def xendit_didukung(code):
	"""Hanya metode yang punya padanan kanal Xendit yang ditawarkan (GoPay/DANA/OVO langsung tidak ada di Xendit)."""
	return code in XENDIT_CHANNEL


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


def xendit_fee(j):
	"""Fee yang dipotong Xendit dari invoice lunas (`fees_paid_amount`; cadangan: amount - adjusted_received_amount). None bila tak ada/belum lunas."""
	try:
		f = j.get("fees_paid_amount")
		if f in (None, "") and j.get("adjusted_received_amount") not in (None, ""):
			f = float(j.get("amount") or 0) - float(j["adjusted_received_amount"])
		f = int(round(float(f))) if f not in (None, "") else None
	except (TypeError, ValueError):
		return None
	return f if f and f > 0 else None


def fetch_status(order_id, gateway=None):
	"""Status transaksi dari penyedia (terautentikasi kunci server, jadi dipercaya). `gateway` = penyedia permintaan itu ('midtrans'/'xendit').
	Kembalikan (status_internal|None, jumlah) atau None."""
	if (gateway or provider()) == "pivot":
		try:
			raw = frappe.db.get_value("Permintaan Pembayaran", {"order_id": order_id}, "raw_response")
			sid = (frappe.parse_json(raw or "{}") or {}).get("id")
			if not sid:
				return None
			data = (_pcall("GET", "/v2/payments/" + str(sid), _pivot_token()) or {}).get("data") or {}
		except (GatewayError, OSError, ValueError):
			return None
		a = data.get("amount")
		return PIVOT_STATUS.get(str(data.get("status", "")).upper()), (a.get("value") if isinstance(a, dict) else a)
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
		return XENDIT_STATUS.get(str(j.get("status", "")).upper()), j.get("amount"), xendit_fee(j)
	if not enabled():
		return None
	try:
		j = _call("GET", _urls()["core"] + f"/v2/{order_id}/status")
	except (GatewayError, OSError):
		return None
	return STATUS_MAP.get(j.get("transaction_status")), j.get("gross_amount")
