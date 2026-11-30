"""Pengiriman OTP lewat WA gateway: badan/ header benar, kegagalan generik, kode tidak bocor."""
import json
from unittest import mock

import frappe
from frappe.tests import IntegrationTestCase

from donasionline import notify
from donasionline.api import auth


class _R:
	def __init__(self, code=200):
		self.status_code = code


def _atur(**kw):
	s = frappe.get_single("Pengaturan Donasi")
	s.update(kw)
	s.flags.ignore_mandatory = True
	s.save(ignore_permissions=True)
	frappe.clear_cache(doctype="Pengaturan Donasi")
	return s


class TestNotify(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Guest")
		self.asli = frappe.local.conf.get("donasionline_otp_dev_echo")
		frappe.local.conf.donasionline_otp_dev_echo = False
		_atur(otp_channel="WhatsApp", wa_url="https://wa.example/api/messages/send", wa_auth_header="x-api-key", wa_token="TOKEN-UJI-RAHASIA",
			wa_body='{"deviceId": "dev1", "to": "{phone}", "type": "text", "text": "{message}"}')

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.local.conf.donasionline_otp_dev_echo = self.asli
		frappe.db.rollback()

	def test_otp_terkirim_dengan_badan_dan_header_benar(self):
		with mock.patch("requests.post", return_value=_R(200)) as m:
			out = auth.request_otp("081234567890")
		self.assertTrue(out["ok"])
		self.assertNotIn("dev_code", out)  # kode TIDAK dikembalikan ke klien
		self.assertEqual(m.call_args.args[0], "https://wa.example/api/messages/send")
		self.assertEqual(m.call_args.kwargs["headers"]["x-api-key"], "TOKEN-UJI-RAHASIA")
		body = json.loads(m.call_args.kwargs["data"].decode())
		self.assertEqual((body["deviceId"], body["to"], body["type"]), ("dev1", "6281234567890", "text"))
		self.assertRegex(body["text"], r"\d{6}")

	def test_kutip_dalam_pesan_tidak_merusak_json(self):
		s = frappe.get_single("Pengaturan Donasi")
		with mock.patch("requests.post", return_value=_R(200)) as m:
			notify._wa(s, "6281", 'Halo "Budi"\nbaris dua \\ garis miring')
		self.assertEqual(json.loads(m.call_args.kwargs["data"].decode())["text"], 'Halo "Budi"\nbaris dua \\ garis miring')

	def test_gateway_gagal_memberi_galat_generik_tanpa_membocorkan_kode_dan_kunci(self):
		logs = []
		with mock.patch("requests.post", return_value=_R(500)), mock.patch("frappe.logger") as lg:
			lg.return_value.error.side_effect = lambda *a, **k: logs.append(a)
			lg.return_value.warning.side_effect = lambda *a, **k: logs.append(a)
			with self.assertRaises(frappe.ValidationError) as e:
				auth.request_otp("081234567891")
		teks = str(e.exception) + json.dumps([str(x) for x in logs])
		self.assertNotIn("TOKEN-UJI-RAHASIA", teks)
		self.assertNotRegex(teks, r"\b\d{6}\b")  # kode OTP tidak muncul di galat/log

	def test_jaringan_putus_galat_generik(self):
		with mock.patch("requests.post", side_effect=ConnectionError("down")):
			with self.assertRaises(frappe.ValidationError):
				auth.request_otp("081234567892")

	def test_kanal_log_saja_tidak_mengirim(self):
		_atur(otp_channel="Log saja")
		with mock.patch("requests.post") as m:
			out = auth.request_otp("081234567893")
		m.assert_not_called()
		self.assertNotIn("dev_code", out)

	def test_url_wa_wajib_https(self):
		_atur(wa_url="http://wa.example/x")
		with mock.patch("requests.post") as m:
			with self.assertRaises(frappe.ValidationError):
				auth.request_otp("081234567894")
		m.assert_not_called()
