"""Optimasi lampiran unggahan Desk agar halaman ringan.

Gambar (PNG/JPG/BMP/TIFF) -> WebP, kualitas 82, sisi terpanjang maks 2000 px, transparansi dipertahankan.
  GIF (bisa animasi), SVG, dan WebP dibiarkan. Bila hasilnya tidak lebih kecil, berkas asli dipakai.
Video (MP4/MOV/M4V/AVI/MKV) -> WebM (VP9 + Opus, lebar maks 1280 px) di antrean "long" lewat ffmpeg,
  karena bisa makan waktu menit. Selama diproses, berkas asli tetap dipakai; setelah selesai alamat di dokumen diganti.

Berlaku hanya untuk berkas PUBLIK pada DocType konten donasi. Dua titik pemicu:
  - File.before_insert: unggahan ke dokumen yang sudah tersimpan (alamat .webp langsung dikembalikan ke Desk);
  - on_update DocType konten: unggahan ke dokumen baru (belum bernama saat unggah), diperiksa ketika dokumen disimpan.
"""
import hashlib
import os
import shutil
import subprocess

import frappe

DOCTYPES = {
	"Kampanye Donasi", "Banner", "Mitra", "Penyaluran", "Artikel", "Video Donasi", "Metode Pembayaran",
	"Misi Kebaikan", "Pool Sponsor Kebaikan", "Hadiah Gamifikasi", "Survei Kepuasan",
}
GAMBAR = {"png", "jpg", "jpeg", "bmp", "tif", "tiff"}
VIDEO = {"mp4", "mov", "m4v", "avi", "mkv"}
MAKS_SISI = 2000
KUALITAS = 82
LEBAR_VIDEO = 1280


def _ext(nama):
	return nama.rsplit(".", 1)[-1].lower() if nama and "." in nama else ""


def _path(url):
	return frappe.get_site_path("public", url.lstrip("/"))


def _tujuan(nama_asal, ext_baru):
	dasar = os.path.basename(nama_asal).rsplit(".", 1)[0]
	nama = f"{dasar}.{ext_baru}"
	if os.path.exists(frappe.get_site_path("public", "files", nama)):
		nama = f"{dasar}-{frappe.generate_hash(length=6)}.{ext_baru}"
	return nama, frappe.get_site_path("public", "files", nama)


def _md5(path):
	h = hashlib.md5()
	with open(path, "rb") as f:
		for b in iter(lambda: f.read(1 << 20), b""):
			h.update(b)
	return h.hexdigest()


def _ke_webp(asal):
	"""Tulis WebP di samping asal. Kembalikan (nama, path) atau None bila gagal / tidak lebih kecil."""
	try:
		from PIL import Image, ImageOps

		with Image.open(asal) as im:
			im = ImageOps.exif_transpose(im)
			if max(im.size) > MAKS_SISI:
				im.thumbnail((MAKS_SISI, MAKS_SISI))
			im = im.convert("RGBA" if ("A" in im.getbands() or im.mode == "P") else "RGB")
			nama, tujuan = _tujuan(asal, "webp")
			im.save(tujuan, "WEBP", quality=KUALITAS, method=4)
	except Exception as e:  # gambar rusak/format aneh: biarkan berkas asli
		frappe.logger("donasionline").warning("WebP gagal untuk %s: %s", os.path.basename(asal), type(e).__name__)
		return None
	if os.path.getsize(tujuan) >= os.path.getsize(asal):
		os.remove(tujuan)
		return None
	return nama, tujuan


def _ganti_alamat(lama, nama_baru, path_baru):
	"""Arahkan semua baris File dan field lampiran yang memakai alamat lama ke berkas baru, lalu hapus berkas lama."""
	baru = "/files/" + nama_baru
	ukuran, md5 = os.path.getsize(path_baru), _md5(path_baru)
	for f in frappe.get_all("File", {"file_url": lama}, pluck="name"):
		frappe.db.set_value("File", f, {"file_url": baru, "file_name": nama_baru, "file_size": ukuran, "content_hash": md5}, update_modified=False)
	for dt in DOCTYPES:
		for df in frappe.get_meta(dt).get("fields", {"fieldtype": ["in", ["Attach", "Attach Image"]]}):
			frappe.db.sql(f"update `tab{dt}` set `{df.fieldname}`=%s where `{df.fieldname}`=%s", (baru, lama))
	p = _path(lama)
	if os.path.exists(p):
		os.remove(p)
	return baru


# ---------- pemicu 1: File.before_insert ----------
def webp_otomatis(doc, method=None):
	if doc.is_folder or doc.is_private or not (doc.file_url or "").startswith("/files/"):
		return
	if doc.attached_to_doctype not in DOCTYPES:
		return
	ext = _ext(doc.file_name or doc.file_url)
	if ext in VIDEO:
		doc.flags.donasi_video = True  # diantrekan setelah baris File tersimpan (after_insert)
		return
	if ext not in GAMBAR or not os.path.exists(_path(doc.file_url)):
		return
	hasil = _ke_webp(_path(doc.file_url))
	if not hasil:
		return
	nama, tujuan = hasil
	os.remove(_path(doc.file_url))
	doc.file_name, doc.file_url = nama, "/files/" + nama
	doc.file_size, doc.content_hash = os.path.getsize(tujuan), _md5(tujuan)


def video_setelah_simpan(doc, method=None):
	if doc.flags.donasi_video:
		antrekan_video(doc.file_url)


# ---------- pemicu 2: on_update dokumen konten ----------
def optimasi_dokumen(doc, method=None):
	if doc.doctype not in DOCTYPES:
		return
	for df in doc.meta.get("fields", {"fieldtype": ["in", ["Attach", "Attach Image"]]}):
		url = doc.get(df.fieldname) or ""
		if url.startswith("/files/") and not os.path.exists(_path(url)):
			# Form Desk yang terbuka sebelum konversi selesai menyimpan alamat lama kembali:
			# bila hasil konversinya ada, pakai itu.
			url = _alamat_hasil_konversi(doc, df.fieldname, url)
		if not url.startswith("/files/") or not os.path.exists(_path(url)):
			continue
		ext = _ext(url)
		if ext in GAMBAR:
			hasil = _ke_webp(_path(url))
			if hasil:
				baru = _ganti_alamat(url, *hasil)
				doc.set(df.fieldname, baru)  # nilai di memori ikut baru (form Desk memuat ulang)
		elif ext in VIDEO:
			antrekan_video(url)


def _alamat_hasil_konversi(doc, fieldname, url):
	"""Alamat berkas hasil konversi (nama sama, .webm/.webp) bila berkas asal sudah diganti; kalau tidak ada, alamat semula."""
	dasar, ext = url.rsplit(".", 1) if "." in url else (url, "")
	baru_ext = "webm" if ext.lower() in VIDEO else "webp" if ext.lower() in GAMBAR else None
	if not baru_ext or not os.path.exists(_path(f"{dasar}.{baru_ext}")):
		return url
	baru = f"{dasar}.{baru_ext}"
	doc.set(fieldname, baru)
	if not doc.is_new() and frappe.db.exists(doc.doctype, doc.name):
		frappe.db.set_value(doc.doctype, doc.name, fieldname, baru, update_modified=False)
	return baru


# ---------- video ----------
def antrekan_video(url):
	if not shutil.which("ffmpeg"):
		frappe.logger("donasionline").warning("ffmpeg tidak tersedia: video %s tidak dikonversi", os.path.basename(url))
		return
	frappe.enqueue("donasionline.media.ubah_video", queue="long", timeout=3600, url=url, enqueue_after_commit=True,
		job_id=f"webm:{url}", deduplicate=True)


def ubah_video(url):
	asal = _path(url)
	if not os.path.exists(asal):
		return {"ok": False, "alasan": "berkas asal tidak ada"}
	nama, tujuan = _tujuan(asal, "webm")
	sementara = tujuan + ".part"
	cmd = [
		"ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", asal,
		"-vf", f"scale='min({LEBAR_VIDEO},iw)':-2", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "34",
		"-deadline", "good", "-cpu-used", "4", "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k", "-f", "webm", sementara,
	]
	try:
		r = subprocess.run(cmd, capture_output=True, text=True, timeout=3300)
	except subprocess.TimeoutExpired:
		_hapus(sementara)
		return {"ok": False, "alasan": "waktu habis"}
	if r.returncode != 0 or not os.path.exists(sementara):
		_hapus(sementara)
		frappe.logger("donasionline").error("ffmpeg gagal untuk %s: %s", os.path.basename(asal), (r.stderr or "")[-300:])
		return {"ok": False, "alasan": "ffmpeg gagal"}
	if os.path.getsize(sementara) >= os.path.getsize(asal):
		_hapus(sementara)
		return {"ok": False, "alasan": "tidak lebih kecil"}
	os.replace(sementara, tujuan)
	baru = _ganti_alamat(url, nama, tujuan)
	frappe.db.commit()
	return {"ok": True, "url": baru}


def _hapus(p):
	if os.path.exists(p):
		os.remove(p)
