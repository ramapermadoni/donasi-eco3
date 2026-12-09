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


class TestBersihkanJurnalDemo(IntegrationTestCase):
	def test_bersihkan_jurnal_hanya_donasi_contoh(self):
		from donasionline.setup import demo, seed
		from donasionline.tests.test_w4_jurnal import mk

		co = seed.run()
		s = frappe.get_single("Pengaturan Donasi")
		s.posting_enabled = 1
		s.save()
		try:
			contoh = mk(co, "infak_bebas", 50000)
			asli = mk(co, "infak_bebas", 70000)
			contoh.db_set("utm_source", demo.MARK)
			contoh.mark_paid()
			asli.mark_paid()
			contoh.reload(); asli.reload()
			self.assertTrue(contoh.je_receipt and asli.je_receipt)
			from donasionline import journals as J
			from frappe.utils import today

			je_settle = J.settle("SET-UJI-DEMO", [contoh.name], today())  # E5 hanya memuat donasi contoh
			self.assertTrue(frappe.db.exists("Journal Entry", {"name": je_settle, "docstatus": 1}))

			sim = demo.bersihkan_jurnal()  # simulasi: tidak mengubah apa pun
			self.assertTrue(sim["simulasi"])
			self.assertIn(contoh.je_receipt, sim["jurnal"])
			self.assertNotIn(asli.je_receipt, sim["jurnal"])
			self.assertTrue(frappe.db.exists("Journal Entry", contoh.je_receipt))

			self.assertIn(je_settle, sim["jurnal"])
			je_contoh = [x for x in (contoh.je_receipt, contoh.je_amil, je_settle) if x]
			demo.bersihkan_jurnal(simulasi=0, commit=0)
			for je in je_contoh:
				self.assertFalse(frappe.db.exists("Journal Entry", je))
				self.assertFalse(frappe.db.exists("GL Entry", {"voucher_no": je}))
			contoh.reload()
			self.assertFalse(contoh.je_receipt)
			self.assertFalse(contoh.settled)
			self.assertTrue(frappe.db.exists("Donation", contoh.name))  # donasinya tetap
			self.assertTrue(frappe.db.exists("Journal Entry", {"name": asli.je_receipt, "docstatus": 1}))  # yang asli utuh
		finally:
			frappe.db.rollback()
