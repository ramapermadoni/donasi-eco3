import frappe
from unittest import mock

from frappe.tests import IntegrationTestCase

from donasionline import gateway
from donasionline.api import donation, payment
from donasionline.setup import import_snapshot, seed

KEY = "xnd_development_TESTKEY123"
TOKEN = "tok-verifikasi-uji"


class R:
	def __init__(self, j, code=200):
		self._j, self.status_code = j, code

	def json(self):
		return self._j


class TestXendit(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		seed.run()
		import_snapshot.run()
		frappe.db.commit()

	def setUp(self):
		frappe.set_user("Administrator")
		ps = frappe.get_doc("Pengaturan Donasi")
		ps.payment_gateway = "Xendit"
		ps.xendit_secret_key = KEY
		ps.xendit_callback_token = TOKEN
		ps.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Pengaturan Donasi")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		frappe.clear_cache(doctype="Pengaturan Donasi")

	def _donasi(self, amount=30000):
		return donation.create(campaign_id="sedekah", amount=amount, donor_name="Tes", donor_phone="081234567890")["donation_id"]

	def test_xendit_buat_invoice(self):
		resp = {"id": "inv-1", "status": "PENDING", "invoice_url": "https://checkout-staging.xendit.co/web/inv-1", "expiry_date": "x"}
		with mock.patch("requests.request", return_value=R(resp)) as m:
			r = payment.create(self._donasi(), "qris")
		args, kw = m.call_args
		self.assertEqual(args, ("POST", "https://api.xendit.co/v2/invoices"))
		self.assertEqual(kw["auth"], (KEY, ""))
		self.assertEqual((kw["json"]["external_id"], kw["json"]["amount"], kw["json"]["invoice_duration"]), (r["orderId"], 30000, 86400))
		self.assertEqual(kw["json"]["payment_methods"], ["QRIS"])
		self.assertEqual(r["redirectUrl"], resp["invoice_url"])
		pr = frappe.get_all("Permintaan Pembayaran", fields=["gateway", "simulated"], order_by="creation desc", limit=1)[0]
		self.assertEqual((pr.gateway, pr.simulated), ("xendit", 0))

	def test_xendit_hanya_tampilkan_metode_yang_didukung(self):
		kode = [m["code"] for m in payment.methods()["methods"]]
		self.assertIn("qris", kode)
		for tak in ("gopay", "dana", "ovo"):
			self.assertNotIn(tak, kode)
		self.assertTrue(all(gateway.xendit_didukung(k) for k in kode))
		qris = [m for m in payment.methods()["methods"] if m["code"] == "qris"][0]
		self.assertEqual(qris["name"], "QRIS")
		self.assertIn("GoPay", qris["note"])  # QRIS bisa dipindai dari GoPay
		with self.assertRaises(frappe.ValidationError):
			payment.create(self._donasi(), "gopay")

	def test_xendit_kanal_ditolak_diulang_tanpa_kanal(self):
		ok = R({"id": "i", "invoice_url": "https://checkout-staging.xendit.co/web/i"})
		with mock.patch("requests.request", side_effect=[R({"error_code": "API_VALIDATION_ERROR", "message": "payment_methods"}, 400), ok]) as m:
			r = payment.create(self._donasi(), "bni_va")
		self.assertEqual(m.call_count, 2)
		self.assertNotIn("payment_methods", m.call_args_list[1].kwargs["json"])
		self.assertTrue(r["redirectUrl"])

	def test_xendit_galat_generik_tanpa_kunci(self):
		with mock.patch("requests.request", return_value=R({"error_code": "INVALID_API_KEY", "message": "bad " + KEY}, 401)):
			with self.assertRaises(frappe.ValidationError) as c:
				payment.create(self._donasi(), "qris")
		self.assertNotIn("xnd_", str(c.exception))

	def test_xendit_webhook_token_dan_konfirmasi(self):
		did = self._donasi()
		with mock.patch("requests.request", return_value=R({"id": "i", "invoice_url": "https://x.co/i"})):
			r = payment.create(did, "qris")
		oid = r["orderId"]
		frappe.set_user("Guest")
		# token salah / tanpa token -> ditolak
		with mock.patch("frappe.get_request_header", return_value="salah"):
			with self.assertRaises(frappe.PermissionError):
				payment.webhook_xendit(external_id=oid, status="PAID", amount=30000)
		# token benar tapi Xendit menjawab belum bayar -> diabaikan (tidak percaya isi webhook)
		with mock.patch("frappe.get_request_header", return_value=TOKEN), mock.patch("requests.request", return_value=R([{"status": "PENDING", "amount": 30000}])):
			self.assertTrue(payment.webhook_xendit(external_id=oid, status="PAID", amount=30000)["ignored"])
		self.assertEqual(frappe.db.get_value("Donation", {"gateway_order_id": did}, "status"), "Pending")
		# token benar dan Xendit mengonfirmasi (SETTLED pun diterima) -> lunas, idempoten
		with mock.patch("frappe.get_request_header", return_value=TOKEN), mock.patch("requests.request", return_value=R([{"status": "SETTLED", "amount": 30000, "fees_paid_amount": 2220}])):
			self.assertEqual(payment.webhook_xendit(external_id=oid, status="PAID", amount=30000)["status"], "paid")
			self.assertTrue(payment.webhook_xendit(external_id=oid, status="PAID", amount=30000)["noop"])
		self.assertEqual(frappe.db.get_value("Donation", {"gateway_order_id": did}, "status"), "Paid")
		self.assertEqual(frappe.db.get_value("Donation", {"gateway_order_id": did}, "fee"), 2220)  # fee nyata Xendit tersimpan untuk E4
		# order tak dikenal dijawab 200
		with mock.patch("frappe.get_request_header", return_value=TOKEN):
			self.assertTrue(payment.webhook_xendit(external_id="tidak-ada", status="PAID")["ignored"])

	def test_xendit_fee_dari_invoice(self):
		self.assertEqual(gateway.xendit_fee({"fees_paid_amount": 2220, "amount": 30000}), 2220)
		self.assertEqual(gateway.xendit_fee({"amount": 30000, "adjusted_received_amount": 27780}), 2220)  # cadangan
		self.assertIsNone(gateway.xendit_fee({"amount": 30000}))
		self.assertIsNone(gateway.xendit_fee({"fees_paid_amount": 0}))
		self.assertIsNone(gateway.xendit_fee({"fees_paid_amount": "x"}))

	def test_xendit_webhook_tanpa_token_terkonfigurasi_ditolak(self):
		ps = frappe.get_doc("Pengaturan Donasi")
		ps.xendit_callback_token = ""
		ps.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Pengaturan Donasi")
		frappe.set_user("Guest")
		with mock.patch("frappe.get_request_header", return_value=""):
			with self.assertRaises(frappe.PermissionError):
				payment.webhook_xendit(external_id="x", status="PAID")

	def test_xendit_poll_status_dan_kedaluwarsa(self):
		did = self._donasi()
		with mock.patch("requests.request", return_value=R({"id": "i", "invoice_url": "https://x.co/i"})):
			r = payment.create(did, "qris")
		with mock.patch("requests.request", return_value=R([{"status": "EXPIRED", "amount": 30000}])) as m:
			self.assertEqual(gateway.fetch_status(r["orderId"], "xendit"), ("expired", 30000, None))
		self.assertEqual(m.call_args.kwargs["params"], {"external_id": r["orderId"]})
		with mock.patch("requests.request", return_value=R([])):
			self.assertIsNone(gateway.fetch_status(r["orderId"], "xendit"))

	def test_pilihan_penyedia_dan_mode_produksi(self):
		self.assertEqual(gateway.provider(), "xendit")
		self.assertTrue(payment.simulasi_diizinkan())  # kunci development
		ps = frappe.get_doc("Pengaturan Donasi")
		ps.xendit_secret_key = "xnd_production_ABC"
		ps.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Pengaturan Donasi")
		self.assertFalse(payment.simulasi_diizinkan())  # produksi: simulasi dilarang
		ps.payment_gateway = "Simulator"
		ps.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Pengaturan Donasi")
		self.assertEqual(gateway.provider(), "simulator")
		self.assertTrue(payment.simulasi_diizinkan())
		ps.payment_gateway = ""
		ps.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Pengaturan Donasi")
		self.assertEqual(gateway.provider(), "simulator")  # kosong + tanpa site_config midtrans = simulator

	def test_pilih_penyedia_tanpa_kunci_ditolak(self):
		from frappe.utils.password import delete_all_passwords_for

		delete_all_passwords_for("Pengaturan Donasi", "Pengaturan Donasi")  # kosongkan semua kunci tersimpan (rollback di tearDown)
		frappe.clear_cache(doctype="Pengaturan Donasi")
		ps = frappe.get_doc("Pengaturan Donasi")
		with self.assertRaises(frappe.ValidationError):  # masih Xendit tanpa kunci
			ps.save(ignore_permissions=True)
		ps = frappe.get_doc("Pengaturan Donasi")
		ps.payment_gateway = "Midtrans"
		frappe.local.conf.pop("midtrans_server_key", None)
		with self.assertRaises(frappe.ValidationError):
			ps.save(ignore_permissions=True)
