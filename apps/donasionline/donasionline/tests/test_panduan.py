import frappe
from frappe.tests import IntegrationTestCase


class TestPanduan(IntegrationTestCase):
	def test_halaman_panduan_terpasang_dan_ada_di_sidebar(self):
		self.assertTrue(frappe.db.exists("Page", "panduan-donasi"))
		roles = {r.role for r in frappe.get_doc("Page", "panduan-donasi").roles}
		self.assertTrue({"System Manager", "Petugas Donasi"} <= roles)
		isi = {(i.link_type, i.link_to) for i in frappe.get_doc("Sidebar", "Donasi Online").items}
		self.assertIn(("Page", "panduan-donasi"), isi)
