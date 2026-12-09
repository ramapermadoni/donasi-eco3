"""/api/notifications: lonceng + halaman /notifikasi. Sumber: DocType `Notifikasi Donor` (lihat donasionline.notifikasi)."""
import frappe
from frappe.utils import cint, now_datetime

from donasionline.api._util import current_donor
from donasionline.notifikasi import DT, KATEGORI

KOSONG = {"unread": 0, "per_kategori": {}, "items": [], "has_more": False}


def _item(r):
	return {
		"id": r.name, "kategori": r.kategori, "judul": r.judul, "isi": r.isi, "tautan": r.tautan, "aksi_label": r.aksi_label,
		"read": bool(r.read_at), "waktu": r.modified,
	}


@frappe.whitelist(allow_guest=True)
def list_notifications(kategori=None, start=0, limit=20):
	"""Daftar notifikasi donor yang login (terbaru dulu). `unread`/`per_kategori` = jumlah belum dibaca (bukan hanya halaman ini)."""
	d = current_donor(required=False)
	if not d:
		return dict(KOSONG)
	limit = max(1, min(cint(limit) or 20, 50))
	start = max(0, cint(start))
	filt = {"donor": d.name}
	if kategori in KATEGORI:
		filt["kategori"] = kategori
	rows = frappe.get_all(DT, filt, ["name", "kategori", "judul", "isi", "tautan", "aksi_label", "read_at", "creation", "modified"],
		order_by="modified desc", limit_start=start, limit_page_length=limit + 1)
	per = {k: n for k, n in frappe.db.sql(f"select kategori, count(*) from `tab{DT}` where donor=%s and read_at is null group by kategori", d.name)}
	return {"unread": sum(per.values()), "per_kategori": per, "items": [_item(r) for r in rows[:limit]], "has_more": len(rows) > limit}


@frappe.whitelist(methods=["POST"])
def mark_read(id=None, kategori=None):
	"""Tandai dibaca: satu notifikasi (`id`), satu kategori, atau semuanya (tanpa argumen)."""
	d = current_donor()
	now = now_datetime()
	cond, args = "donor=%s and read_at is null", [d.name]
	if id:
		cond += " and name=%s"
		args.append(id)
	elif kategori in KATEGORI:
		cond += " and kategori=%s"
		args.append(kategori)
	frappe.db.sql(f"update `tab{DT}` set read_at=%s where {cond}", [now, *args])
	if not id and kategori in (None, "", "doa"):
		# doa: jumlah pengamin baru dihitung dari Doa Amin yang belum dibaca -> ikut ditandai agar amin berikutnya mulai dari nol
		frappe.db.sql(
			"update `tabDoa Amin` a join `tabDonation` dn on dn.name=a.donation set a.read_at=%s where dn.donor=%s and a.read_at is null", (now, d.name))
	elif id and frappe.db.get_value(DT, id, "kategori") == "doa":
		don = frappe.db.get_value(DT, id, "ref_name")
		frappe.db.sql("update `tabDoa Amin` set read_at=%s where donation=%s and read_at is null", (now, don))
	return {"ok": True}
