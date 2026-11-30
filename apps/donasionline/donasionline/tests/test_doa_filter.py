import frappe
from frappe.tests import IntegrationTestCase

from donasionline import doa_filter
from donasionline.api import doa, donation


class TestDoaFilter(IntegrationTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def ids(self):
		r = doa.list_doa(take=30)
		return [x["id"] for x in (r["items"] if isinstance(r, dict) else r)]

	def test_pola_curiga(self):
		for t, h in (
			("hubungi 0812-3456-7890", None), ("wa 081234567890 ya", "nomor telepon"), ("+62 812 3456 7890", "nomor telepon"),
			("kunjungi www.situs.com", "tautan"), ("https://x.example/abc", "tautan"), ("cek promo.xyz sekarang", "tautan"),
			("kirim ke abc@mail.com", "alamat email"), ("menang togel besar", "kata terlarang (togel)"),
		):
			r = doa_filter.alasan_curiga(t)
			if h:
				self.assertEqual(r, h, t)
			else:
				self.assertTrue(r, t)  # "hubungi" saja sudah kata terlarang

	def test_doa_wajar_lolos(self):
		for t in ("Semoga Allah menyembuhkan ibu saya, aamiin.", "Barakallah, semoga berkah untuk semua", "Doakan kami 3 hari ini sehat", "", None, "Rp10.000 untuk anak yatim"):
			self.assertIsNone(doa_filter.alasan_curiga(t), t)

	def test_donasi_curiga_tersembunyi_tapi_tercatat(self):
		frappe.set_user("Guest")
		aman = donation.create(campaign_id="sedekah", amount=10000, message="Semoga berkah")["donation_id"]
		bahaya = donation.create(campaign_id="sedekah", amount=10000, message="beli di www.judi.com")["donation_id"]
		frappe.set_user("Administrator")
		a = frappe.get_doc("Donation", {"gateway_order_id": aman})
		b = frappe.get_doc("Donation", {"gateway_order_id": bahaya})
		self.assertEqual((a.doa_disembunyikan, b.doa_disembunyikan), (0, 1))
		self.assertEqual(b.status, "Pending")
		self.assertEqual(b.amount, 10000)  # donasi tetap tercatat
		self.assertTrue(b.doa_disembunyikan_alasan.startswith("Otomatis:"))
		for d in (a, b):
			d.db_set({"status": "Paid", "paid_at": frappe.utils.add_days(frappe.utils.now_datetime(), 1)})
		ids = self.ids()
		self.assertIn(aman, ids)
		self.assertNotIn(bahaya, ids)
		doa.tampilkan(bahaya)  # petugas menilai wajar
		ids2 = self.ids()
		self.assertIn(bahaya, ids2)
