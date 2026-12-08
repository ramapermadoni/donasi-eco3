import frappe
from frappe.tests import IntegrationTestCase

from donasionline.api import campaign, doa
from donasionline.setup import demo


class TestDemo(IntegrationTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_pasang_idempoten_dan_status_wakaf_terbuka(self):
		# situs uji bisa menumpuk doa sisa tes lain (ada yang commit): sisihkan sementara, dikembalikan oleh rollback
		frappe.db.sql("update `tabDonation` set message='' where status='Paid'")
		n0 = {t: frappe.db.count(t) for t in ("Donation", "Mitra", "Kampanye Donasi", "Penerusan Wakaf")}
		demo.pasang(commit=0)
		demo.pasang(commit=0)  # tidak menggandakan
		self.assertEqual(frappe.db.count("Donation") - n0["Donation"], len(demo.DOA))
		self.assertEqual(frappe.db.count("Penerusan Wakaf") - n0["Penerusan Wakaf"], 1)
		frappe.set_user("Guest")
		s = campaign.wakaf_status(demo.SLUG_WAKAF)
		self.assertTrue(s["open"] and s["wakaf"])
		self.assertEqual(s["nazhir"]["noBwi"], "DEMO-0001")
		self.assertEqual(s["received"], sum(x[1] for x in demo.DOA))
		self.assertGreater(s["forwarded"], 0)
		self.assertEqual(round(s["remaining"]), round(s["received"] - s["forwarded"]))
		r = doa.list_doa(take=30)
		items = r["items"] if isinstance(r, dict) else r
		teks = " ".join(str(x) for x in items)
		self.assertIn("amal jariyah", teks)

	def test_lepas_menghapus_hanya_data_demo(self):
		n0 = {t: frappe.db.count(t) for t in ("Donation", "Mitra", "Kampanye Donasi", "Penerusan Wakaf", "Doa Amin")}
		demo.pasang(commit=0)
		demo.lepas(commit=0)
		self.assertEqual(n0, {t: frappe.db.count(t) for t in n0})
		self.assertFalse(frappe.db.exists("Mitra", {"slug": demo.SLUG_MITRA}))
