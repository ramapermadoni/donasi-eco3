"""Penyaringan otomatis isi doa. Doa yang mencurigakan disembunyikan sejak dibuat (donasi tetap tercatat penuh)
dan muncul di laporan Moderasi Doa untuk ditinjau petugas (tombol Tampilkan bila ternyata wajar).

Bukan pengganti moderasi manusia: hanya menangkap pola yang jelas (nomor telepon, tautan, email, kata terlarang).
"""
import re

TAUTAN = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(?:com|id|net|org|xyz|io|me|co|info|biz|link|top|site|online|shop)\b)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TELEPON = re.compile(r"(?:\+?\d[\s\-.()]*){9,}")
KATA = (
	"judi", "togel", "slot gacor", "slot online", "pinjol", "pinjaman online", "casino", "kasino", "bokep", "porno", "viagra",
	"kontol", "memek", "bangsat", "anjing", "babi", "jual beli", "wa me", "whatsapp", "hubungi",
)


def alasan_curiga(teks):
	"""Kembalikan alasan singkat bila teks perlu ditinjau, selain itu None."""
	t = (teks or "").strip()
	if not t:
		return None
	low = t.lower()
	if EMAIL.search(t):
		return "alamat email"
	if TAUTAN.search(t):
		return "tautan"
	if TELEPON.search(t):
		return "nomor telepon"
	for k in KATA:
		if re.search(r"\b" + re.escape(k) + r"\b", low):
			return f"kata terlarang ({k})"
	return None
