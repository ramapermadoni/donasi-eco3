"""Membuat aset visual untuk paket data contoh (gambar program, banner, avatar, video 3 rasio). Semua dibuat sendiri (gradasi + bentuk
sederhana), tanpa foto/ikon pihak lain. Hasil ke ui/public/contoh/ (dibangun ke public/ui lewat `npm run build:gabung`).

Zona aman: elemen penting (lambang, teks) hanya di tengah (gambar 16:9 yang dipotong 4:3 di kartu tetap utuh; video vertikal menghindari
tombol di sisi kanan dan bagian bawah yang tertutup judul/penyelenggara).

Pakai:  python3 tools/buat_aset_contoh.py        (butuh Pillow dan ffmpeg)
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

KELUAR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui", "public", "contoh")
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"

PALET = {
	"air": ("#0e7490", "#38bdf8"), "pendidikan": ("#4338ca", "#818cf8"), "kesehatan": ("#be123c", "#fb7185"), "pangan": ("#b45309", "#fbbf24"),
	"masjid": ("#047857", "#34d399"), "bencana": ("#1e3a8a", "#60a5fa"), "ekonomi": ("#9a3412", "#fb923c"), "alquran": ("#0f766e", "#5eead4"),
	"umum": ("#005399", "#3b9be0"), "zakat": ("#166534", "#86efac"),
}


def hex2rgb(h):
	h = h.lstrip("#")
	return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def gradasi(w, h, a, b, arah=0.6):
	"""Gradasi diagonal a -> b."""
	ra, rb = hex2rgb(a), hex2rgb(b)
	img = Image.new("RGB", (w, h))
	px = img.load()
	for y in range(h):
		for x in range(w):
			t = min(1.0, max(0.0, (x / w) * (1 - arah) + (y / h) * arah))
			px[x, y] = tuple(int(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))
	return img


def gradasi_cepat(w, h, a, b):
	"""Versi cepat (kecil lalu diperbesar) untuk video."""
	kecil = gradasi(max(2, w // 16), max(2, h // 16), a, b)
	return kecil.resize((w, h), Image.BILINEAR)


def lambang(jenis, ukuran, warna=(255, 255, 255, 255)):
	"""Lambang putih sederhana pada kanvas persegi transparan (digambar 4x lalu diperkecil agar halus)."""
	s = ukuran * 4
	im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	P = lambda x, y: (x * s, y * s)
	R = lambda x0, y0, x1, y1: [x0 * s, y0 * s, x1 * s, y1 * s]
	if jenis in ("air", "sumur"):
		d.ellipse(R(0.23, 0.35, 0.77, 0.89), fill=warna)
		d.polygon([P(0.5, 0.06), P(0.25, 0.55), P(0.75, 0.55)], fill=warna)
		d.ellipse(R(0.36, 0.55, 0.46, 0.65), fill=(0, 0, 0, 0))
	elif jenis == "pendidikan":
		d.polygon([P(0.08, 0.24), P(0.47, 0.31), P(0.47, 0.82), P(0.08, 0.75)], fill=warna)
		d.polygon([P(0.92, 0.24), P(0.53, 0.31), P(0.53, 0.82), P(0.92, 0.75)], fill=warna)
		for k in range(3):
			y = 0.4 + k * 0.1
			d.line([P(0.15, y - 0.03), P(0.4, y + 0.01)], fill=(0, 0, 0, 0), width=int(s * 0.018))
			d.line([P(0.85, y - 0.03), P(0.6, y + 0.01)], fill=(0, 0, 0, 0), width=int(s * 0.018))
	elif jenis in ("kesehatan", "umum", "zakat"):
		d.ellipse(R(0.12, 0.17, 0.52, 0.57), fill=warna)
		d.ellipse(R(0.48, 0.17, 0.88, 0.57), fill=warna)
		d.polygon([P(0.14, 0.46), P(0.86, 0.46), P(0.5, 0.88)], fill=warna)
		if jenis == "kesehatan":
			d.rectangle(R(0.45, 0.28, 0.55, 0.62), fill=(0, 0, 0, 0))
			d.rectangle(R(0.33, 0.40, 0.67, 0.50), fill=(0, 0, 0, 0))
	elif jenis == "pangan":
		d.polygon([P(0.14, 0.46), P(0.86, 0.46), P(0.75, 0.86), P(0.25, 0.86)], fill=warna)
		d.arc(R(0.27, 0.1, 0.73, 0.78), 180, 360, fill=warna, width=int(s * 0.05))
		for x in (0.38, 0.5, 0.62):
			d.line([P(x, 0.54), P(x, 0.78)], fill=(0, 0, 0, 0), width=int(s * 0.025))
	elif jenis == "masjid":
		d.pieslice(R(0.28, 0.14, 0.72, 0.62), 180, 360, fill=warna)
		d.rectangle(R(0.28, 0.38, 0.72, 0.86), fill=warna)
		d.polygon([P(0.5, 0.04), P(0.46, 0.15), P(0.54, 0.15)], fill=warna)
		for x0 in (0.1, 0.8):
			d.rectangle(R(x0, 0.3, x0 + 0.1, 0.86), fill=warna)
			d.polygon([P(x0 + 0.05, 0.12), P(x0 - 0.01, 0.3), P(x0 + 0.11, 0.3)], fill=warna)
		d.pieslice(R(0.43, 0.6, 0.57, 0.92), 180, 360, fill=(0, 0, 0, 0))
		d.rectangle(R(0.43, 0.75, 0.57, 0.86), fill=(0, 0, 0, 0))
	elif jenis == "bencana":
		d.polygon([P(0.12, 0.45), P(0.5, 0.12), P(0.88, 0.45)], fill=warna)
		d.rectangle(R(0.22, 0.45, 0.78, 0.74), fill=warna)
		for k, y in enumerate((0.66, 0.78, 0.9)):
			pts = [P(0.04 + i * 0.02, y + 0.03 * math.sin(i * 0.9 + k)) for i in range(0, 49)]
			d.line(pts, fill=warna, width=int(s * 0.035))
		d.rectangle(R(0.44, 0.52, 0.56, 0.74), fill=(0, 0, 0, 0))
	elif jenis == "ekonomi":
		for k, y in enumerate((0.62, 0.46, 0.30)):
			d.rectangle(R(0.22, y, 0.78, y + 0.16), fill=warna)
			d.ellipse(R(0.22, y - 0.07, 0.78, y + 0.07), fill=warna)
			d.ellipse(R(0.22, y + 0.09, 0.78, y + 0.23), fill=warna)
			d.line([P(0.22, y + 0.02), P(0.78, y + 0.02)], fill=(0, 0, 0, 0), width=int(s * 0.012))
	elif jenis == "alquran":
		d.polygon([P(0.1, 0.4), P(0.47, 0.47), P(0.47, 0.9), P(0.1, 0.83)], fill=warna)
		d.polygon([P(0.9, 0.4), P(0.53, 0.47), P(0.53, 0.9), P(0.9, 0.83)], fill=warna)
		d.ellipse(R(0.34, 0.04, 0.66, 0.36), fill=warna)
		d.ellipse(R(0.42, 0.02, 0.74, 0.34), fill=(0, 0, 0, 0))
	return im.resize((ukuran, ukuran), Image.LANCZOS)


def latar_pola(w, h, a, b, benih=0):
	"""Gradasi + lingkaran lembut (pola) agar tidak datar. Pola di tepi, lambang di tengah (zona aman)."""
	img = gradasi(w, h, a, b).convert("RGBA")
	lap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
	d = ImageDraw.Draw(lap)
	pos = [(0.08, 0.2, 0.28), (0.92, 0.8, 0.34), (0.15, 0.95, 0.2), (0.88, 0.1, 0.18), (0.5, 1.05, 0.3), (0.5, -0.1, 0.22)]
	for i, (x, y, r) in enumerate(pos):
		rr = r * min(w, h) * (1 + 0.15 * ((benih + i) % 3))
		d.ellipse([x * w - rr, y * h - rr, x * w + rr, y * h + rr], fill=(255, 255, 255, 26 + 10 * ((benih + i) % 3)))
	return Image.alpha_composite(img, lap)


def gambar(nama, jenis, w=1600, h=900, benih=0, warna=None):
	a, b = warna or PALET[jenis]
	img = latar_pola(w, h, a, b, benih)
	e = int(min(w, h) * 0.5)  # lambang <= 50% sisi pendek: aman untuk potongan 4:3 dan 1:1
	glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
	ImageDraw.Draw(glow).ellipse([w / 2 - e * 0.75, h / 2 - e * 0.75, w / 2 + e * 0.75, h / 2 + e * 0.75], fill=(255, 255, 255, 38))
	img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(e * 0.08)))
	lb = lambang(jenis, e)
	img.alpha_composite(lb, (int(w / 2 - e / 2), int(h / 2 - e / 2)))
	img.convert("RGB").save(os.path.join(KELUAR, "gambar", nama + ".webp"), "WEBP", quality=80, method=6)


def avatar(nama, huruf, warna):
	s = 4
	im = Image.new("RGBA", (256 * s, 256 * s), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	d.ellipse([0, 0, 256 * s - 1, 256 * s - 1], fill=hex2rgb(warna) + (255,))
	d.ellipse([20 * s, 20 * s, 236 * s, 236 * s], outline=(255, 255, 255, 90), width=4 * s)
	f = ImageFont.truetype(FONT, 118 * s)
	bb = d.textbbox((0, 0), huruf, font=f)
	d.text(((256 * s - (bb[2] - bb[0])) / 2 - bb[0], (256 * s - (bb[3] - bb[1])) / 2 - bb[1]), huruf, font=f, fill=(255, 255, 255, 255))
	im.resize((256, 256), Image.LANCZOS).save(os.path.join(KELUAR, "avatar", nama + ".webp"), "WEBP", quality=85)


# --- video ----------------------------------------------------------------------------------------------------------
def ease(t):
	t = max(0.0, min(1.0, t))
	return 1 - (1 - t) ** 3


def bingkai_video(w, h, t, durasi, jenis, baris, vertikal):
	a, b = PALET[jenis]
	geser = 0.5 + 0.5 * math.sin(t / durasi * math.pi * 2)
	img = gradasi_cepat(w, h, a, b).convert("RGBA")
	lap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
	d = ImageDraw.Draw(lap)
	for i, (x, y, r) in enumerate([(0.2, 0.25, 0.25), (0.85, 0.7, 0.3), (0.5, 0.95, 0.22)]):
		rr = r * min(w, h) * (1 + 0.08 * math.sin(t * 1.3 + i))
		cx, cy = x * w + (geser - 0.5) * 0.06 * w * (1 if i % 2 else -1), y * h
		d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255, 30))
	img = Image.alpha_composite(img, lap)
	# zona aman: vertikal -> isi di sepertiga atas-tengah (bawah tertutup judul/penyelenggara, kanan tertutup tombol); lainnya -> tengah
	cx = w * (0.46 if vertikal else 0.5)
	cy = h * (0.36 if vertikal else 0.42)
	e = int(min(w, h) * (0.34 if vertikal else 0.36) * (1 + 0.04 * math.sin(t * 2.2)))
	lb = lambang(jenis, e)
	pop = ease(t / 0.8)
	if pop < 1:
		lb = lb.resize((max(2, int(e * (0.6 + 0.4 * pop))),) * 2, Image.LANCZOS)
		lb.putalpha(lb.getchannel("A").point(lambda v: int(v * pop)))
	img.alpha_composite(lb, (int(cx - lb.width / 2), int(cy - lb.height / 2)))
	d2 = ImageDraw.Draw(img)
	ukuran = int(min(w, h) * (0.062 if vertikal else 0.07))
	f = ImageFont.truetype(FONT, ukuran)
	y0 = cy + e / 2 + ukuran * 0.9
	for i, teks in enumerate(baris):
		m = ease((t - 0.7 - i * 0.35) / 0.6)
		if m <= 0:
			continue
		bb = d2.textbbox((0, 0), teks, font=f)
		tw = bb[2] - bb[0]
		x = cx - tw / 2
		y = y0 + i * ukuran * 1.35 + (1 - m) * ukuran * 0.8
		tl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
		ImageDraw.Draw(tl).text((x - bb[0], y - bb[1]), teks, font=f, fill=(255, 255, 255, int(255 * m)))
		img = Image.alpha_composite(img, tl)
	return img.convert("RGB")


def video(nama, w, h, jenis, baris, vertikal=False, durasi=6, fps=24):
	jalur = os.path.join(KELUAR, "video", nama + ".mp4")
	p = subprocess.Popen(
		["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-an",
		 "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", jalur],
		stdin=subprocess.PIPE,
	)
	n = durasi * fps
	for i in range(n):
		p.stdin.write(bingkai_video(w, h, i / fps, durasi, jenis, baris, vertikal).tobytes())
	p.stdin.close()
	p.wait()
	poster = bingkai_video(w, h, 3.2, durasi, jenis, baris, vertikal)
	poster.save(os.path.join(KELUAR, "video", nama + ".webp"), "WEBP", quality=78)


def main():
	for sub in ("gambar", "avatar", "video"):
		os.makedirs(os.path.join(KELUAR, sub), exist_ok=True)
	for i, (jenis, benih) in enumerate((("umum", 0), ("zakat", 1), ("alquran", 2)), 1):
		gambar(f"banner-{i}", jenis, w=1920, h=1080, benih=benih)  # banner beranda baku 16:9 (sama dengan banner situs asal)
	if "--hanya-banner" in sys.argv:
		return
	prog = [("air", "air", 0), ("beasiswa", "pendidikan", 1), ("kesehatan", "kesehatan", 2), ("sembako", "pangan", 3), ("musala", "masjid", 4),
		("banjir", "bencana", 5), ("modal", "ekonomi", 6), ("mushaf", "alquran", 7), ("sumur", "air", 8), ("subuh", "umum", 9)]
	for nama, jenis, benih in prog:
		gambar("program-" + nama, jenis, benih=benih)
	for nama, jenis, benih in (("zakat", "zakat", 1), ("fidyah", "pangan", 2), ("adab", "umum", 3), ("laporan", "pendidikan", 4), ("kabar", "air", 5)):
		gambar("artikel-" + nama, jenis, benih=benih)
	for nama, huruf, warna in (("mitra-1", "Y", "#005399"), ("mitra-2", "L", "#047857"), ("mitra-3", "K", "#9a3412"), ("mitra-4", "M", "#4338ca"),
		("org-1", "A", "#be123c"), ("org-2", "R", "#0e7490"), ("org-3", "S", "#b45309"), ("org-4", "D", "#0f766e")):
		avatar(nama, huruf, warna)
	video("tegak", 720, 1280, "air", ["[Contoh]", "Air bersih untuk", "Dusun Karang Tengah"], vertikal=True)
	video("persegi", 720, 720, "pendidikan", ["[Contoh]", "Beasiswa santri yatim"])
	video("mendatar", 1280, 720, "pangan", ["[Contoh]", "Sembako untuk dhuafa Ramadan"])
	print("selesai:", KELUAR)


if __name__ == "__main__":
	sys.exit(main())
