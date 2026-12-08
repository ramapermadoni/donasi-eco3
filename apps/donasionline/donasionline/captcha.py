"""Anti-bot Cloudflare Turnstile untuk penulisan oleh TAMU.

Aktif hanya bila site_config memuat turnstile_secret_key DAN saklar "Cloudflare Turnstile aktif" (Pengaturan Fitur) menyala. Pengguna yang sudah login tidak ditantang
(mereka sudah lolos OTP yang dijaga tantangan ini). Secret key tidak pernah dikirim ke klien atau dicatat di log.
"""
import frappe
from frappe import _

VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
TIMEOUT = 8


def enabled():
	from donasionline import fitur

	return bool(frappe.local.conf.get("turnstile_secret_key")) and fitur.aktif("turnstile_aktif")


def site_key():
	return frappe.local.conf.get("turnstile_site_key") or ""


def _remote_ip():
	try:
		return frappe.local.request_ip
	except Exception:
		return None


def require(token):
	"""Lempar ValidationError bila tantangan wajib tetapi tidak lolos. No-op bila nonaktif atau pemanggil sudah login."""
	if not enabled() or frappe.session.user != "Guest":
		return
	if not token or not isinstance(token, str) or len(token) > 4096:
		frappe.throw(_("Verifikasi keamanan diperlukan. Muat ulang halaman lalu coba lagi."), frappe.ValidationError)
	import requests

	data = {"secret": frappe.local.conf.get("turnstile_secret_key"), "response": token}
	ip = _remote_ip()
	if ip:
		data["remoteip"] = ip
	try:
		r = requests.post(VERIFY_URL, data=data, timeout=TIMEOUT)
		ok = r.status_code == 200 and bool(r.json().get("success"))
	except Exception as e:  # jaringan/JSON: tertutup, tanpa membocorkan rincian
		frappe.logger("donasionline").error("Turnstile tidak dapat diverifikasi: %s", type(e).__name__)
		ok = False
	if not ok:
		frappe.throw(_("Verifikasi keamanan gagal. Muat ulang halaman lalu coba lagi."), frappe.ValidationError)
