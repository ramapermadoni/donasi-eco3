import io
import os

import frappe
from frappe.tests import IntegrationTestCase
from PIL import Image


def _png(w, h, alpha=False):
	"""Gambar mirip foto (bertekstur) agar PNG besar dan WebP jelas lebih kecil."""
	g = Image.effect_noise((w, h), 64)
	im = Image.merge("RGB", (g, g.point(lambda v: v // 2 + 40), g.point(lambda v: 255 - v // 3)))
	if alpha:
		im.putalpha(Image.linear_gradient("L").resize((w, h)))
	b = io.BytesIO()
	im.save(b, "PNG")
	return b.getvalue()


class TestMediaWebp(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def unggah(self, nama, isi, dt="Kampanye Donasi", privat=0):
		name = frappe.db.get_value(dt, {}) if dt else None
		return frappe.get_doc({"doctype": "File", "file_name": nama, "content": isi, "is_private": privat,
			"attached_to_doctype": dt, "attached_to_name": name, "attached_to_field": "image_url"}).insert(ignore_permissions=True)

	def test_png_menjadi_webp_dan_dikecilkan(self):
		f = self.unggah("uji-besar.png", _png(3000, 1500))
		self.assertTrue(f.file_url.endswith(".webp"), f.file_url)
		path = frappe.get_site_path("public", f.file_url.lstrip("/"))
		self.assertTrue(os.path.exists(path))
		with Image.open(path) as im:
			self.assertEqual(im.format, "WEBP")
			self.assertLessEqual(max(im.size), 2000)
		self.assertFalse(os.path.exists(frappe.get_site_path("public", "files", "uji-besar.png")))
		os.remove(path)

	def test_transparansi_dipertahankan(self):
		f = self.unggah("uji-alpha.png", _png(400, 300, alpha=True))
		path = frappe.get_site_path("public", f.file_url.lstrip("/"))
		if f.file_url.endswith(".webp"):
			with Image.open(path) as im:
				self.assertIn("A", im.getbands())
		os.remove(path)

	def test_tidak_lebih_kecil_tetap_asli(self):
		b = io.BytesIO()
		Image.new("RGB", (8, 8), (0, 83, 153)).save(b, "PNG", optimize=True)  # PNG mungil: WebP tak lebih kecil
		f = self.unggah("uji-mungil.png", b.getvalue())
		path = frappe.get_site_path("public", f.file_url.lstrip("/"))
		self.assertTrue(os.path.exists(path))
		os.remove(path)

	def test_bukan_doctype_konten_atau_privat_tidak_diubah(self):
		for f in (self.unggah("uji-lain.png", _png(50, 50), dt="ToDo"), self.unggah("uji-privat.png", _png(50, 50), privat=1)):
			self.assertTrue(f.file_url.endswith(".png"), f.file_url)
			p = frappe.get_site_path(*(["private"] if f.is_private else ["public"]), "files", f.file_name)
			if os.path.exists(p):
				os.remove(p)
