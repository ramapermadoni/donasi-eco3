"""Gambar unggahan Desk diubah otomatis ke WebP agar halaman ringan.

Berlaku untuk berkas PUBLIK yang dilampirkan ke DocType konten donasi (kampanye, banner, mitra, dst.).
PNG/JPG/BMP/TIFF -> WebP (kualitas 82, transparansi dipertahankan), sisi terpanjang maks 2000 px.
GIF (bisa animasi), SVG, dan WebP dibiarkan. Bila hasil WebP tidak lebih kecil, berkas asli dipakai.
Dijalankan pada File.before_insert (setelah berkas tertulis ke disk, sebelum baris File disimpan),
sehingga alamat yang dikembalikan ke Desk sudah alamat .webp.
"""
import os

import frappe

DOCTYPES = {
	"Kampanye Donasi", "Banner", "Mitra", "Penyaluran", "Artikel", "Video Donasi", "Metode Pembayaran",
	"Misi Kebaikan", "Pool Sponsor Kebaikan", "Hadiah Gamifikasi", "Survei Kepuasan",
}
UBAH = {"png", "jpg", "jpeg", "bmp", "tif", "tiff"}
MAKS_SISI = 2000
KUALITAS = 82


def webp_otomatis(doc, method=None):
	if doc.is_folder or doc.is_private or not doc.file_url or not doc.file_url.startswith("/files/"):
		return
	if doc.attached_to_doctype not in DOCTYPES:
		return
	nama = doc.file_name or os.path.basename(doc.file_url)
	ext = nama.rsplit(".", 1)[-1].lower() if "." in nama else ""
	if ext not in UBAH:
		return
	asal = frappe.get_site_path("public", doc.file_url.lstrip("/"))
	if not os.path.exists(asal):
		return
	try:
		from PIL import Image, ImageOps

		with Image.open(asal) as im:
			im = ImageOps.exif_transpose(im)
			if max(im.size) > MAKS_SISI:
				im.thumbnail((MAKS_SISI, MAKS_SISI))
			im = im.convert("RGBA" if ("A" in im.getbands() or im.mode == "P") else "RGB")
			dasar = nama.rsplit(".", 1)[0]
			tujuan_nama = dasar + ".webp"
			tujuan = frappe.get_site_path("public", "files", tujuan_nama)
			if os.path.exists(tujuan):
				tujuan_nama = f"{dasar}-{frappe.generate_hash(length=6)}.webp"
				tujuan = frappe.get_site_path("public", "files", tujuan_nama)
			im.save(tujuan, "WEBP", quality=KUALITAS, method=4)
	except Exception as e:  # gambar rusak/format aneh: biarkan berkas asli
		frappe.logger("donasionline").warning("WebP gagal untuk %s: %s", nama, type(e).__name__)
		return
	baru = os.path.getsize(tujuan)
	if baru >= os.path.getsize(asal):
		os.remove(tujuan)
		return
	os.remove(asal)
	doc.file_name = tujuan_nama
	doc.file_url = "/files/" + tujuan_nama
	doc.file_size = baru
	with open(tujuan, "rb") as f:
		import hashlib

		doc.content_hash = hashlib.md5(f.read()).hexdigest()
