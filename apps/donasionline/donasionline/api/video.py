"""Interaksi halaman Video: suka, simpan, komentar, laporkan komentar.

Semua aksi butuh masuk (donor). Hitungan = angka dasar di Video Donasi (isian petugas) + aksi nyata pengguna.
Komentar yang mencurigakan (nomor telepon, tautan, kata terlarang) disembunyikan diam-diam dari publik;
penulisnya tetap melihatnya. Komentar yang dilaporkan 3 donor berbeda ikut disembunyikan.
"""
import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import get_datetime

from donasionline.api._util import current_donor, mask_name
from donasionline.api.campaign import _lalu
from donasionline.doa_filter import alasan_curiga

MAKS_KOMENTAR = 300
AMBANG_LAPOR = 3


def _angka(v):
	s = str(v or "").strip()
	return int(s) if s.isdigit() else 0


def _video(video):
	if not video or not frappe.db.exists("Video Donasi", video):
		frappe.throw(_("Video tidak ditemukan"), frappe.DoesNotExistError)
	return video


def _hitung(jenis, target):
	return frappe.db.count("Reaksi Video", {"jenis": jenis, "target": target})


def _jumlah_komentar(video):
	return frappe.db.count("Komentar Video", {"video": video, "disembunyikan": 0})


def _ringkas(video):
	v = frappe.db.get_value("Video Donasi", video, ["likes", "comments"], as_dict=True)
	return {"likes": _angka(v.likes) + _hitung("suka", video), "comments": _angka(v.comments) + _jumlah_komentar(video)}


@frappe.whitelist(allow_guest=True)
def state():
	"""Hitungan semua video + status suka/simpan pengguna yang masuk. {id: {likes, comments, liked, saved}}."""
	donor = current_donor(required=False)
	saya = {}
	if donor:
		for r in frappe.get_all("Reaksi Video", {"donor": donor.name, "jenis": ["in", ["suka", "simpan"]]}, ["jenis", "target"]):
			saya.setdefault(r.target, set()).add(r.jenis)
	out = {}
	for v in frappe.get_all("Video Donasi", pluck="name"):
		out[v] = {**_ringkas(v), "liked": "suka" in saya.get(v, ()), "saved": "simpan" in saya.get(v, ())}
	return out


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=60, seconds=60)
def toggle(video, jenis):
	"""Suka / simpan: nyalakan bila belum, matikan bila sudah. Mengembalikan status baru dan hitungan."""
	if jenis not in ("suka", "simpan"):
		frappe.throw(_("Jenis tidak dikenal"), frappe.ValidationError)
	_video(video)
	donor = current_donor()
	kunci = f"{jenis}|{video}|{donor.name}"
	ada = frappe.db.get_value("Reaksi Video", {"kunci": kunci})
	if ada:
		frappe.delete_doc("Reaksi Video", ada, ignore_permissions=True, force=True)
	else:
		frappe.get_doc({"doctype": "Reaksi Video", "jenis": jenis, "target": video, "donor": donor.name, "kunci": kunci}).insert(ignore_permissions=True)
	return {"active": not ada, **_ringkas(video)}


def _item(r, saya):
	return {"id": r.name, "name": mask_name(r.nama_tampil), "text": r.isi, "when": _lalu(get_datetime(r.creation)), "mine": r.donor == saya}


@frappe.whitelist(allow_guest=True)
def comments(video, offset=0, limit=20):
	"""Komentar terbaru. Yang disembunyikan hanya terlihat oleh penulisnya."""
	_video(video)
	donor = current_donor(required=False)
	saya = donor.name if donor else None
	flt = [["video", "=", video]]
	or_flt = [["disembunyikan", "=", 0]] + ([["donor", "=", saya]] if saya else [])
	rows = frappe.get_all("Komentar Video", filters=flt, or_filters=or_flt, fields=["name", "nama_tampil", "isi", "creation", "donor"],
		order_by="creation desc", start=max(0, int(offset)), limit=min(int(limit), 50))
	return {"total": _jumlah_komentar(video), "rows": [_item(r, saya) for r in rows]}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=10, seconds=60)
def comment_add(video, text):
	_video(video)
	donor = current_donor()
	teks = " ".join(str(text or "").split())
	if not teks:
		frappe.throw(_("Komentar tidak boleh kosong"), frappe.ValidationError)
	if len(teks) > MAKS_KOMENTAR:
		frappe.throw(_("Komentar maksimal {0} karakter").format(MAKS_KOMENTAR), frappe.ValidationError)
	alasan = alasan_curiga(teks)
	d = frappe.get_doc({"doctype": "Komentar Video", "video": video, "donor": donor.name, "nama_tampil": donor.full_name, "isi": teks,
		"disembunyikan": 1 if alasan else 0, "alasan": f"Otomatis: {alasan}" if alasan else None}).insert(ignore_permissions=True)
	return {"ok": True, "comment": _item(d, donor.name), "comments": _ringkas(video)["comments"]}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=20, seconds=60)
def comment_report(comment):
	"""Laporkan komentar orang lain (sekali per donor). Mencapai ambang laporan, komentar disembunyikan."""
	donor = current_donor()
	k = frappe.db.get_value("Komentar Video", comment, ["name", "donor", "jumlah_laporan"], as_dict=True)
	if not k:
		frappe.throw(_("Komentar tidak ditemukan"), frappe.DoesNotExistError)
	if k.donor == donor.name:
		frappe.throw(_("Tidak bisa melaporkan komentar sendiri"), frappe.ValidationError)
	kunci = f"lapor|{comment}|{donor.name}"
	if frappe.db.exists("Reaksi Video", {"kunci": kunci}):
		return {"ok": True, "already": True}
	frappe.get_doc({"doctype": "Reaksi Video", "jenis": "lapor", "target": comment, "donor": donor.name, "kunci": kunci}).insert(ignore_permissions=True)
	n = _hitung("lapor", comment)
	nilai = {"jumlah_laporan": n}
	if n >= AMBANG_LAPOR:
		nilai.update({"disembunyikan": 1, "alasan": f"Dilaporkan {n} pengguna"})
	frappe.db.set_value("Komentar Video", comment, nilai, update_modified=False)
	return {"ok": True}


def hapus_terkait_video(doc, method=None):
	"""Video Donasi dihapus: buang komentar dan reaksinya."""
	for c in frappe.get_all("Komentar Video", {"video": doc.name}, pluck="name"):
		frappe.db.delete("Reaksi Video", {"jenis": "lapor", "target": c})
		frappe.delete_doc("Komentar Video", c, ignore_permissions=True, force=True)
	frappe.db.delete("Reaksi Video", {"target": doc.name})


def hapus_milik_donor(donor):
	"""Akun dihapus: buang komentar dan reaksi donor itu."""
	for c in frappe.get_all("Komentar Video", {"donor": donor}, pluck="name"):
		frappe.db.delete("Reaksi Video", {"jenis": "lapor", "target": c})
		frappe.delete_doc("Komentar Video", c, ignore_permissions=True, force=True)
	frappe.db.delete("Reaksi Video", {"donor": donor})
