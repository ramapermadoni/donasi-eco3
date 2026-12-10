"""Membuat 12 PDF laporan contoh (data fiktif) ke ui/public/contoh/laporan/<bulan>.pdf, dipakai paket data contoh (setup/demo.py).

Pakai:  python3 tools/buat_laporan_contoh.py     (butuh Pillow; font macOS, ganti FONT bila perlu)
Lalu bangun ulang UI: cd ui && npm run build:gabung
"""
import os

from PIL import Image, ImageDraw, ImageFont

KELUAR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui", "public", "contoh", "laporan")
TEBAL = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
BIASA = "/System/Library/Fonts/Supplemental/Arial.ttf"
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def f(path, size):
	return ImageFont.truetype(path, size)


def buat(i, nama):
	im = Image.new("RGB", (827, 1169), "white")
	d = ImageDraw.Draw(im)
	d.rectangle([0, 0, 827, 150], fill="#005399")
	d.text((50, 45), f"Laporan Donasi {nama}", font=f(TEBAL, 38), fill="white")
	d.text((50, 100), "[Contoh] Laporan bulanan, data fiktif", font=f(BIASA, 20), fill="#cfe3f5")
	d.rounded_rectangle([50, 190, 777, 270], radius=12, fill="#fff7ed", outline="#fb923c", width=2)
	d.text((70, 205), "Dokumen ini hanya contoh untuk demonstrasi. Seluruh angka fiktif.", font=f(BIASA, 19), fill="#7c2d12")
	d.text((70, 235), "Ganti dengan laporan asli di Desk > Laporan Donasi.", font=f(BIASA, 19), fill="#7c2d12")
	total, donatur = 18450000 + i * 1380000, 12 + i
	baris = [("Total donasi masuk", "Rp" + f"{total:,}".replace(",", ".")), ("Jumlah transaksi", str(donatur * 3 + 10)), ("Jumlah donatur", str(donatur)), ("Program aktif", "10")]
	y = 330
	for k, v in baris:
		d.line([50, y, 777, y], fill="#e5e7eb", width=2)
		d.text((60, y + 18), k, font=f(BIASA, 26), fill="#1f272e")
		d.text((767 - d.textlength(v, font=f(TEBAL, 26)), y + 18), v, font=f(TEBAL, 26), fill="#1f272e")
		y += 70
	d.line([50, y, 777, y], fill="#e5e7eb", width=2)
	d.text((50, 1100), "Donasi Online - contoh", font=f(BIASA, 18), fill="#9ca3af")
	im.save(os.path.join(KELUAR, f"{nama.lower()}.pdf"), "PDF", resolution=100)


if __name__ == "__main__":
	os.makedirs(KELUAR, exist_ok=True)
	for i, nama in enumerate(BULAN):
		buat(i, nama)
	print(sorted(os.listdir(KELUAR)))
