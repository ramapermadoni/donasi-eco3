from unittest import mock

import frappe
from frappe.tests import IntegrationTestCase

from donasionline import captcha
from donasionline.api import auth, donation, survey
from donasionline.api import captcha as api_captcha


class _Resp:
	def __init__(self, ok, status=200):
		self.status_code, self._ok = status, ok

	def json(self):
		return {"success": self._ok}


class TestCaptcha(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Guest")

	def tearDown(self):
		frappe.set_user("Administrator")
		for k in ("turnstile_secret_key", "turnstile_site_key"):
			frappe.local.conf.pop(k, None)
		frappe.db.rollback()

	def aktif(self):
		frappe.local.conf.turnstile_secret_key = "RAHASIA-UJI"
		frappe.local.conf.turnstile_site_key = "KUNCI-PUBLIK-UJI"
		frappe.db.set_single_value("Pengaturan Fitur", "turnstile_aktif", 1)  # bawaan mati; di-rollback di tearDown

	def test_nonaktif_tanpa_kunci_tidak_menghalangi(self):
		self.assertFalse(captcha.enabled())
		captcha.require(None)  # tidak melempar
		self.assertEqual(api_captcha.config(), {"enabled": False, "siteKey": ""})

	def test_config_hanya_site_key(self):
		self.aktif()
		c = api_captcha.config()
		self.assertEqual(c, {"enabled": True, "siteKey": "KUNCI-PUBLIK-UJI"})
		self.assertNotIn("RAHASIA-UJI", str(c))

	def test_tamu_wajib_token_dan_verifikasi_server(self):
		self.aktif()
		for bad in (None, "", 123, "x" * 5000):
			with self.assertRaises(frappe.ValidationError):
				captcha.require(bad)
		with mock.patch("requests.post", return_value=_Resp(False)) as m:
			with self.assertRaises(frappe.ValidationError):
				captcha.require("token-palsu")
			self.assertEqual(m.call_args.kwargs["data"]["secret"], "RAHASIA-UJI")
		with mock.patch("requests.post", return_value=_Resp(True)):
			captcha.require("token-sah")  # lolos

	def test_gangguan_jaringan_tertutup(self):
		self.aktif()
		with mock.patch("requests.post", side_effect=ConnectionError("x")):
			with self.assertRaises(frappe.ValidationError):
				captcha.require("token")

	def test_pengguna_login_tidak_ditantang(self):
		self.aktif()
		frappe.set_user("Administrator")
		captcha.require(None)

	def test_endpoint_tamu_dijaga(self):
		self.aktif()
		with self.assertRaises(frappe.ValidationError):
			auth.request_otp("081234567890")
		with self.assertRaises(frappe.ValidationError):
			donation.create(campaign_id="sedekah", amount=10000)
		with self.assertRaises(frappe.ValidationError):
			auth.register_donor(name="Bot", phone="081234567899")
		self.assertFalse(frappe.db.exists("Donor", {"phone": "6281234567899"}))
		s = survey.get(lang="id")
		if s.get("enabled"):
			with self.assertRaises(frappe.ValidationError):
				survey.submit(s["surveyId"], 3)
		with mock.patch("requests.post", return_value=_Resp(True)):
			self.assertTrue(donation.create(campaign_id="sedekah", amount=10000, cf_token="ok")["donation_id"])
