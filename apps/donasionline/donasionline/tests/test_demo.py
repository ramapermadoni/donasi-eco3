import frappe
from frappe.tests import IntegrationTestCase

from donasionline.api import campaign
from donasionline.setup import demo


class TestDemo(IntegrationTestCase):
	def setUp(self):
		demo.lepas(commit=0)  # situs uji bisa sudah berisi paket contoh; rollback di tearDown mengembalikannya

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_pasang_idempoten_dan_isi_paket(self):
		r1 = demo.pasang(commit=0)
		r2 = demo.pasang(commit=0)  # tidak menggandakan
		self.assertEqual(r1, r2)
		self.assertEqual(r1, {"mitra": 4, "kampanye": 10, "donasi": 45, "penyaluran": 6, "artikel": 5, "donor": 5, "video": 3})
		st = dict(frappe.db.sql("select status, count(*) from tabDonation where utm_source=%s group by status", demo.MARK))
		self.assertEqual(st, {"Paid": 38, "Pending": 4, "Expired": 2, "Failed": 1})
		sembako = frappe.db.get_value("Kampanye Donasi", {"slug": "contoh-sembako-dhuafa-ramadan"})
		from donasionline.api._util import raised

		self.assertEqual(int(raised(sembako) * 100 // 30000000), 91)  # dekat target (uji notifikasi 90%)
		self.assertTrue(frappe.db.get_value("Kampanye Donasi", {"slug": "contoh-sumur-bor-sukamaju"}, "target_amount") <= raised(frappe.db.get_value("Kampanye Donasi", {"slug": "contoh-sumur-bor-sukamaju"})))
		self.assertEqual(frappe.db.count("Laporan Donasi", {"judul": ["like", "[Contoh]%"]}), 3)
		self.assertTrue(frappe.db.get_value("Kampanye Donasi", {"slug": "contoh-air-bersih-karang-tengah"}, "title").startswith("[Contoh] "))
		self.assertEqual(frappe.db.count("Kampanye Donasi", {"is_system": 1, "is_sample": 1}), 0)
		frappe.set_user("Guest")
		self.assertFalse(campaign.wakaf_status("wakaf-umum")["open"] is None)

	def test_lepas_menghapus_hanya_data_demo(self):
		n0 = {t: frappe.db.count(t) for t in ("Donation", "Mitra", "Kampanye Donasi", "Penyaluran", "Artikel", "Banner", "Video Donasi", "Donor", "Doa Amin", "Laporan Donasi")}
		demo.pasang(commit=0)
		self.assertGreater(frappe.db.count("Donation"), n0["Donation"])
		demo.lepas(commit=0)
		self.assertEqual(n0, {t: frappe.db.count(t) for t in n0})
