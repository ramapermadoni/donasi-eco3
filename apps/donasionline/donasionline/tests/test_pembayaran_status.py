"""Status pembayaran dari gateway: gagal, kedaluwarsa, tak dikenal, tak cocok, dan tidak boleh mundur."""
import frappe
from frappe.tests import IntegrationTestCase

from donasionline import gateway
from donasionline.api import donation, payment

KUNCI = "SB-KUNCI-UJI"


class TestPembayaranStatus(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Guest")
		frappe.local.conf.midtrans_server_key = KUNCI

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.local.conf.pop("midtrans_server_key", None)
		frappe.db.rollback()

	def buat(self, amount=25000):
		pid = donation.create(campaign_id="sedekah", amount=amount, donor_name="Tes")["donation_id"]
		oid = payment.create(pid, "qris")["orderId"]
		return pid, oid

	def kirim(self, oid, status, gross="25000.00", code="200", sig_gross=None):
		sig = gateway.signature(oid, code, sig_gross or gross, KUNCI)
		return payment.webhook(order_id=oid, status_code=code, gross_amount=gross, signature_key=sig, transaction_status=status)

	def test_deny_dan_cancel_menjadi_failed(self):
		for st in ("deny", "cancel", "failure"):
			pid, oid = self.buat()
			self.assertEqual(self.kirim(oid, st)["status"], "failed")
			self.assertEqual(donation.status(pid)["status"], "failed")

	def test_expire_menjadi_expired(self):
		pid, oid = self.buat()
		self.assertEqual(self.kirim(oid, "expire")["status"], "expired")
		self.assertEqual(donation.status(pid)["status"], "expired")

	def test_paid_final_tidak_mundur(self):
		pid, oid = self.buat()
		self.kirim(oid, "settlement")
		for st in ("expire", "cancel", "deny"):
			self.assertTrue(self.kirim(oid, st)["noop"])
		self.assertEqual(donation.status(pid)["status"], "paid")

	def test_status_tak_dikenal_diabaikan(self):
		pid, oid = self.buat()
		self.assertTrue(self.kirim(oid, "pending")["ignored"])
		self.assertEqual(donation.status(pid)["status"], "pending")

	def test_order_tak_dikenal_dengan_tanda_tangan_sah_dijawab_ok(self):
		self.assertTrue(self.kirim("ORDER-TAK-ADA", "settlement")["ignored"])

	def test_jumlah_tak_cocok_ditolak_dan_donasi_tetap_pending(self):
		pid, oid = self.buat(25000)
		with self.assertRaises(frappe.ValidationError):
			self.kirim(oid, "settlement", gross="1000.00")
		self.assertEqual(donation.status(pid)["status"], "pending")

	def test_tanda_tangan_palsu_ditolak(self):
		pid, oid = self.buat()
		with self.assertRaises(frappe.PermissionError):
			payment.webhook(order_id=oid, status_code="200", gross_amount="25000.00", signature_key="palsu", transaction_status="settlement")
		with self.assertRaises(frappe.PermissionError):  # tanda tangan milik jumlah lain
			self.kirim(oid, "settlement", gross="25000.00", sig_gross="1.00")
		self.assertEqual(donation.status(pid)["status"], "pending")

	def test_pembayaran_terlambat_setelah_expired_ditolak(self):
		"""Perilaku saat ini: donasi Expired tidak bisa dihidupkan lagi oleh settlement susulan (butuh penanganan manual)."""
		pid, oid = self.buat()
		self.kirim(oid, "expire")
		with self.assertRaises(frappe.ValidationError):
			self.kirim(oid, "settlement")
		self.assertEqual(donation.status(pid)["status"], "expired")
