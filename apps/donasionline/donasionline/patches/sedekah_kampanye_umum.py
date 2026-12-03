"""Kampanye `sedekah` = dana sedekah umum (tujuan form donasi Beranda dan Shadaqa Rutin), bukan kampanye yang dipajang.
Ditandai is_system seperti zakat/wakaf/fidyah: tidak tampil di daftar kampanye, tetap menerima donasi. Judul dan gambar dari situs asal dibuang."""
import frappe


def execute():
	name = frappe.db.get_value("Kampanye Donasi", {"slug": "sedekah"})
	if not name:
		return
	vals = {"is_system": 1, "is_featured": 0}
	if (frappe.db.get_value("Kampanye Donasi", name, "title") or "") in ("", "Jemput Keberkahan Dengan Sedekah"):
		vals.update(title="Sedekah Umum", nama_kampanye="Sedekah Umum")
	img = frappe.db.get_value("Kampanye Donasi", name, "image_url") or ""
	if "sedekah.id" in img or "dtpeduli" in img or img == "/akun-hero.webp":
		vals["image_url"] = None
	frappe.db.set_value("Kampanye Donasi", name, vals, update_modified=False)
