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


class TestBundleBahasaInggris(IntegrationTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_bundle_memuat_terjemahan_inggris_yang_dibersihkan(self):
		frappe.db.set_value("Pengaturan Donasi", None, "konten_contoh_dibersihkan", 1)
		k = frappe.db.get_value("Kampanye Donasi", {"is_active": 1, "is_system": 0, "status": ["!=", "draft"]})
		if not k:
			c = frappe.get_doc({"doctype": "Kampanye Donasi", "kode_kampanye": "EN-UJI", "nama_kampanye": "Uji EN", "slug": "uji-en", "fund_type": "infak_bebas",
				"program": frappe.db.get_value("Kampanye Donasi", {}, "program"), "is_active": 1, "status": "aktif"}).insert(ignore_permissions=True)
			k = c.name
		frappe.db.set_value("Kampanye Donasi", k, {"title_en": "English Title", "description_en": PAYLOAD})
		slug = frappe.db.get_value("Kampanye Donasi", k, "slug")
		b = content.bundle()
		self.assertTrue(b["replace"])
		self.assertEqual(b["en"][slug]["title"], "English Title")
		self.bersih_en(b["en"][slug]["body"])

	def bersih_en(self, teks):
		low = teks.lower()
		for k in BAHAYA:
			self.assertNotIn(k, low)
