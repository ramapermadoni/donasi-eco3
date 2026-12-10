import frappe
from frappe.tests import IntegrationTestCase

from donasionline.api.donation import program_kampanye


class TestProgramKampanye(IntegrationTestCase):
	def test_kampanye_tanpa_program_jatuh_ke_umum(self):
		co = frappe.db.get_single_value("Pengaturan Donasi", "company")
		umum = frappe.db.get_value("Cost Center", {"company": co, "cost_center_name": "Umum", "is_group": 0})
		self.assertTrue(umum)
		k = frappe.db.get_value("Kampanye Donasi", {"slug": "sedekah"})
		awal = frappe.db.get_value("Kampanye Donasi", k, "program")
		try:
			frappe.db.set_value("Kampanye Donasi", k, "program", None)
			self.assertEqual(program_kampanye(frappe.get_doc("Kampanye Donasi", k)), umum)
			self.assertEqual(frappe.db.get_value("Kampanye Donasi", k, "program"), umum)
		finally:
			frappe.db.set_value("Kampanye Donasi", k, "program", awal)


class TestSeedCompanyRename(IntegrationTestCase):
	def test_seed_run_memakai_company_pengaturan(self):
		from donasionline.setup import seed

		co = frappe.db.get_single_value("Pengaturan Donasi", "company")
		self.assertTrue(frappe.db.exists("Account", {"company": co, "account_number": "1-0000"}))
		self.assertEqual(seed.run(), co)
		self.assertEqual(frappe.db.count("Company", {"abbr": frappe.db.get_value("Company", co, "abbr")}), 1)
