import frappe
from frappe.tests import IntegrationTestCase


class TestPanduan(IntegrationTestCase):
	def test_halaman_panduan_terpasang_dan_ada_di_sidebar(self):
		self.assertTrue(frappe.db.exists("Page", "panduan-donasi"))
		roles = {r.role for r in frappe.get_doc("Page", "panduan-donasi").roles}
		self.assertTrue({"System Manager", "Petugas Donasi"} <= roles)
		isi = {(i.link_type, i.link_to) for i in frappe.get_doc("Sidebar", "Donasi Online").items}
		self.assertIn(("Page", "panduan-donasi"), isi)


class TestSeedPengaturan(IntegrationTestCase):
	def test_perusahaan_terisi_bawaan_site_diganti_yang_diseed(self):
		from donasionline.setup import seed

		asli = frappe.db.get_single_value("Pengaturan Donasi", "company")
		cc_asli = frappe.db.get_single_value("Pengaturan Donasi", "cost_center_operasional")
		try:
			frappe.db.set_single_value("Pengaturan Donasi", "company", "Company Lain Tanpa Bagan")
			frappe.db.set_single_value("Pengaturan Donasi", "cost_center_operasional", None)
			seed.ensure_settings(asli)
			self.assertEqual(frappe.db.get_single_value("Pengaturan Donasi", "company"), asli)
			self.assertTrue(frappe.db.get_single_value("Pengaturan Donasi", "cost_center_operasional"))
		finally:
			frappe.db.set_single_value("Pengaturan Donasi", "company", asli)
			frappe.db.set_single_value("Pengaturan Donasi", "cost_center_operasional", cc_asli)
