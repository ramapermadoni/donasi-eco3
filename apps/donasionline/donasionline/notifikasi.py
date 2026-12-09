"""Notifikasi donor (lonceng + halaman /notifikasi). Disimpan di DocType `Notifikasi Donor`, dibuat saat kejadian.

Kategori: transaksi (belum bayar/sukses/gagal/kedaluwarsa), kabar (artikel, kampanye, penyaluran, laporan), doa (doa diaminkan), info (pengumuman).
- Hanya donor yang punya akun (Donor.user); donasi tamu tidak punya penerima.
- Idempoten lewat `dedup_key` (unik): kejadian yang berulang (webhook ganda, job ulang) tidak membuat baris dobel.
- Kegagalan membuat notifikasi TIDAK boleh menggagalkan pembayaran/penyimpanan: pemanggil memakai `aman()`.
"""
import frappe
from frappe.utils import add_to_date, now_datetime

DT = "Notifikasi Donor"
KATEGORI = ("transaksi", "kabar", "doa", "info")
RETENSI_HARI = 90
BATCH = 500


def aman(fn, *a, **kw):
	"""Jalankan pembuat notifikasi tanpa pernah melempar (dicatat di Error Log)."""
	try:
		return fn(*a, **kw)
	except Exception:
		frappe.log_error(title="Notifikasi gagal dibuat")
		return None


def buat(donor, kategori, judul, isi=None, tautan=None, dedup_key=None, aksi_label=None, ref_doctype=None, ref_name=None):
	"""Buat satu notifikasi. Mengembalikan nama baris baru, atau None bila sudah ada / tanpa penerima."""
	if not donor or kategori not in KATEGORI or not dedup_key:
		return None
	if frappe.db.exists(DT, {"dedup_key": dedup_key}):
		return None
	doc = frappe.get_doc({
		"doctype": DT, "donor": donor, "kategori": kategori, "judul": (judul or "")[:140], "isi": isi, "tautan": tautan,
		"aksi_label": aksi_label, "ref_doctype": ref_doctype, "ref_name": ref_name, "dedup_key": dedup_key[:140],
	})
	try:
		doc.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:  # balapan dua proses: yang kedua diam
		return None
	return doc.name


def _rp(n):
	return "Rp" + f"{int(n or 0):,}".replace(",", ".")


# --- transaksi -------------------------------------------------------------------------------------------------------
def transaksi(d, status=None):
	"""Notifikasi status donasi `d` (doc Donation) untuk donor pemiliknya. `status` bawaan: status sekarang."""
	if not d.donor:
		return None
	st = status or d.status
	tautan = f"/donasi/{d.gateway_order_id}"
	kamp = d.campaign_title or "donasimu"
	nom = _rp(d.amount)
	if st == "Pending":
		return buat(d.donor, "transaksi", "Menunggu pembayaran", f"Donasi {nom} untuk {kamp} belum dibayar.", tautan,
			f"trx:{d.name}:pending", "Lanjutkan pembayaran", "Donation", d.name)
	# status akhir: notifikasi "menunggu" sudah tidak benar -> hapus agar tombol lanjut bayar tidak menyesatkan
	frappe.db.delete(DT, {"dedup_key": f"trx:{d.name}:pending"})
	frappe.db.delete(DT, {"dedup_key": f"trx:{d.name}:ingat"})
	judul, isi = {
		"Paid": ("Pembayaran berhasil", f"Terima kasih! Donasi {nom} untuk {kamp} sudah kami terima."),
		"Failed": ("Pembayaran gagal", f"Donasi {nom} untuk {kamp} tidak berhasil dibayar."),
		"Expired": ("Pembayaran kedaluwarsa", f"Batas waktu bayar donasi {nom} untuk {kamp} sudah lewat."),
	}.get(st, (None, None))
	if not judul:
		return None
	return buat(d.donor, "transaksi", judul, isi, tautan, f"trx:{d.name}:{st.lower()}", None, "Donation", d.name)


# --- doa -------------------------------------------------------------------------------------------------------------
def _teks_amin(nama, total):
	n = nama[0] if nama else "Seseorang"
	if total <= 1:
		return f"{n} mengaminkan doa anda"
	if total == 2 and len(nama) > 1:
		return f"{n} dan {nama[1]} mengaminkan doa anda"
	return f"{n} dan {total - 1} orang lainnya mengaminkan doa anda"


def doa_sinkron(donation):
	"""Satu notifikasi per doa; tiap amin baru memperbarui isinya dan menandainya belum dibaca lagi."""
	d = frappe.db.get_value("Donation", donation, ["name", "donor", "message"], as_dict=True)
	if not d or not d.donor:
		return None
	total = int(frappe.db.sql("select coalesce(sum(delta),0) from `tabDoa Amin` where donation=%s and read_at is null", d.name)[0][0])
	if total <= 0:
		return None
	nama = [x[0] for x in frappe.db.sql(
		"select distinct actor_name from `tabDoa Amin` where donation=%s and read_at is null and actor_name is not null limit 5", d.name)]
	isi = (f"“{d.message}”" if d.message else None)
	judul = _teks_amin(nama, total)
	key = f"doa:{d.name}"
	nm = frappe.db.get_value(DT, {"dedup_key": key})
	if nm:
		frappe.db.set_value(DT, nm, {"judul": judul[:140], "isi": isi, "read_at": None})
		return nm
	return buat(d.donor, "doa", judul, isi, "/akun", key, None, "Donation", d.name)


# --- penyebaran (kabar, kampanye, penyaluran, laporan, info) ---------------------------------------------------------
def penerima(kampanye=None):
	"""Donor yang punya akun. Dengan `kampanye`: hanya yang pernah berdonasi (Paid) ke kampanye itu."""
	if kampanye:
		rows = frappe.db.sql(
			"select distinct dn.donor from `tabDonation` dn join `tabDonor` r on r.name=dn.donor "
			"where dn.kampanye=%s and dn.status='Paid' and dn.donor is not null and r.user is not null", kampanye)
	else:
		rows = frappe.db.sql("select name from `tabDonor` where user is not null")
	return [r[0] for r in rows]


def sebar(kategori, judul, isi, tautan, dedup_prefix, kampanye=None, ref_doctype=None, ref_name=None):
	"""Antrekan penyebaran ke banyak donor (job latar; tidak memperlambat penyimpanan)."""
	frappe.enqueue("donasionline.notifikasi._sebar_job", queue="short", enqueue_after_commit=True, kategori=kategori, judul=judul, isi=isi,
		tautan=tautan, dedup_prefix=dedup_prefix, kampanye=kampanye, ref_doctype=ref_doctype, ref_name=ref_name)


def _sebar_job(kategori, judul, isi, tautan, dedup_prefix, kampanye=None, ref_doctype=None, ref_name=None):
	return sebar_sekarang(kategori, judul, isi, tautan, dedup_prefix, kampanye, ref_doctype, ref_name)


def sebar_sekarang(kategori, judul, isi, tautan, dedup_prefix, kampanye=None, ref_doctype=None, ref_name=None):
	n = 0
	for i, donor in enumerate(penerima(kampanye), 1):
		if buat(donor, kategori, judul, isi, tautan, f"{dedup_prefix}:{donor}", None, ref_doctype, ref_name):
			n += 1
		if i % BATCH == 0:
			frappe.db.commit()
	return n


# --- doc_events ------------------------------------------------------------------------------------------------------
def _tampil(doc):
	return not doc.get("is_sample")


def artikel_baru(doc, method=None):
	if _tampil(doc):
		aman(sebar, "kabar", doc.title or "Kabar baru", doc.excerpt, f"/artikel/{doc.slug}", f"artikel:{doc.name}", None, "Artikel", doc.name)


def kampanye_baru(doc, method=None):
	# on_update: kampanye yang baru diaktifkan juga ikut; dedup_key mencegah ulang, batas umur mencegah kampanye lama ikut ter-blast
	baru = doc.creation and (now_datetime() - frappe.utils.get_datetime(doc.creation)).days < 3
	if baru and _tampil(doc) and doc.is_active and not doc.is_system and doc.status != "draft":
		aman(sebar, "kabar", "Program baru: " + (doc.title or doc.nama_kampanye or ""), "Ada program donasi baru yang bisa kamu dukung.",
			f"/campaigns/{doc.slug}", f"kampanye:{doc.name}", None, "Kampanye Donasi", doc.name)


def penyaluran_baru(doc, method=None):
	if _tampil(doc):
		aman(sebar, "kabar", "Laporan penyaluran: " + (doc.title or ""), doc.subtitle, f"/penyaluran/{doc.slug}",
			f"penyaluran:{doc.name}", doc.kampanye or None, "Penyaluran", doc.name)


def laporan_baru(doc, method=None):
	aman(sebar, "kabar", "Laporan donasi baru", doc.judul, "/laporan", f"laporan:{doc.name}", None, "Laporan Donasi", doc.name)


# --- target program --------------------------------------------------------------------------------------------------
AMBANG = ((100, "Target tercapai", "Alhamdulillah, program {k} sudah mencapai targetnya. Terima kasih atas donasimu."),
	(90, "Hampir mencapai target", "Program {k} sudah terkumpul 90% dari target. Yuk bantu sampai tuntas."))


def cek_target(kampanye):
	"""Setelah donasi lunas: bila program melewati 90%/100% target, beri tahu donatur program itu (sekali per ambang)."""
	c = frappe.db.get_value("Kampanye Donasi", kampanye, ["name", "title", "nama_kampanye", "slug", "target_amount", "is_system", "is_sample"], as_dict=True)
	if not c or c.is_system or c.is_sample or not c.target_amount:
		return
	from donasionline.api._util import raised

	pct = raised(c.name) / float(c.target_amount) * 100
	for batas, judul, isi in AMBANG:
		if pct >= batas:
			sebar("kabar", judul, isi.format(k=c.title or c.nama_kampanye), f"/campaigns/{c.slug}", f"target{batas}:{c.name}", c.name, "Kampanye Donasi", c.name)
			return  # ambang tertinggi yang terlewati saja


# --- donasi tertunda (job per jam) -----------------------------------------------------------------------------------
INGAT_JAM = 3


def donasi_tertunda():
	"""Per jam: donasi Pending milik donor yang sudah lewat batas -> Expired (+notifikasi); yang tinggal <=3 jam -> pengingat."""
	now = now_datetime()
	for r in frappe.get_all("Donation", {"status": "Pending", "donor": ["is", "set"], "expired_at": ["<", now]}, pluck="name"):
		frappe.db.set_value("Donation", r, "status", "Expired")
		aman(transaksi, frappe.get_doc("Donation", r), "Expired")
	for r in frappe.get_all("Donation", {"status": "Pending", "donor": ["is", "set"], "expired_at": ["between", [now, add_to_date(now, hours=INGAT_JAM)]]}, pluck="name"):
		d = frappe.get_doc("Donation", r)
		aman(buat, d.donor, "transaksi", "Segera selesaikan pembayaran",
			f"Donasi {_rp(d.amount)} untuk {d.campaign_title or 'donasimu'} akan kedaluwarsa dalam beberapa jam.", f"/donasi/{d.gateway_order_id}",
			f"trx:{d.name}:ingat", "Lanjutkan pembayaran", "Donation", d.name)


# --- pembersihan -----------------------------------------------------------------------------------------------------
def bersihkan_lama():
	"""Harian: hapus notifikasi yang sudah dibaca lebih dari RETENSI_HARI hari."""
	batas = add_to_date(now_datetime(), days=-RETENSI_HARI)
	frappe.db.sql(f"delete from `tab{DT}` where read_at is not null and read_at < %s", batas)
