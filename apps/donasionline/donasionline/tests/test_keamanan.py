"""Keamanan keluaran: payload XSS di konten tidak boleh lolos ke API publik (sumber v-html di UI)."""
import frappe
from frappe.tests import IntegrationTestCase

from donasionline.api import campaign, content

PAYLOAD = (
	'<p>aman</p><script>alert(1)</script><img src=x onerror=alert(2)><a href="javascript:alert(3)">klik</a>'
	'<iframe src="https://jahat.example"></iframe><svg onload=alert(4)></svg><div style="background:url(javascript:alert(5))">x</div>'
)
BAHAYA = ("<script", "onerror", "javascript:", "<iframe", "onload", "alert(")


class TestKeamananKeluaran(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Guest")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def bersih(self, teks):
		low = (teks or "").lower()
		for k in BAHAYA:
			self.assertNotIn(k, low, f"{k} lolos: {teks[:200]}")
		self.assertIn("aman", low)  # konten sah tetap ada

	def test_deskripsi_kampanye(self):
		frappe.db.set_value("Kampanye Donasi", {"slug": "sedekah"}, {"description": PAYLOAD, "description_en": PAYLOAD})
		d = campaign.detail("sedekah")
		self.bersih(d["description"])
		self.bersih(d["description_en"])

	def test_artikel(self):
		n = frappe.db.get_value("Artikel", {}, "name")
		self.assertTrue(n)
		frappe.db.set_value("Artikel", n, "body_html", PAYLOAD)
		self.bersih(content.artikel_detail(frappe.db.get_value("Artikel", n, "slug"))["body"])

	def test_penyaluran(self):
		n = frappe.db.get_value("Penyaluran", {}, "name")
		self.assertTrue(n)
		frappe.db.set_value("Penyaluran", n, "description", PAYLOAD)
		self.bersih(content.penyaluran_detail(frappe.db.get_value("Penyaluran", n, "slug"))["description"])

	def test_halaman_legal(self):
		n = frappe.db.get_value("Halaman Legal", {}, "name")
		self.assertTrue(n)
		frappe.db.set_value("Halaman Legal", n, "body_html", PAYLOAD)
		self.bersih(content.legal(frappe.db.get_value("Halaman Legal", n, "slug"), "id")["html"])
