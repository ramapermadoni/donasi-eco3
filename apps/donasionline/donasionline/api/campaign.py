"""/api/campaigns/*"""
import frappe
from frappe import _

from donasionline.api._util import campaign_by_key, clean, feed_item, mask_name, raised

FIELDS = ["name", "slug", "title", "nama_kampanye", "image_url", "target_amount", "category", "is_featured", "home_rank", "is_system"]


def _row(r):
	return {
		"id": r.name, "slug": r.slug, "title": r.title or r.nama_kampanye, "image_url": r.image_url,
		"target_amount": r.target_amount or 0, "raised_amount": raised(r.name),
	}


@frappe.whitelist(allow_guest=True)
def list_campaigns(limit=200, offset=0, category=None):
	filters = {"is_active": 1, "is_system": 0, "status": ["!=", "draft"]}
	if category:
		filters["category"] = category
	rows = frappe.get_all("Kampanye Donasi", filters, FIELDS, order_by="creation desc", limit=1000)
	rows.sort(key=lambda r: (not r.home_rank, r.home_rank or 0))  # 0/kosong = tanpa peringkat
	rows = rows[int(offset): int(offset) + min(int(limit), 500)]
	return {"campaigns": [_row(r) for r in rows]}


@frappe.whitelist(allow_guest=True)
def detail(slug):
	name = campaign_by_key(slug)
	if not name:
		frappe.throw("Kampanye tidak ditemukan", frappe.DoesNotExistError)
	d = frappe.get_doc("Kampanye Donasi", name)
	mitra = frappe.db.get_value("Mitra", d.mitra, ["slug", "mitra_name", "mitra_type", "avatar_url", "verified"], as_dict=True) if d.mitra else None
	return {
		**_row(d), "description": clean(d.description), "organizer": {"name": d.organizer_name, "avatar": d.organizer_avatar},
		"category": d.category, "mitra": mitra, "title_en": d.title_en, "description_en": clean(d.description_en),
	}


@frappe.whitelist(allow_guest=True)
def donors(slug, offset=0, limit=20):
	name = campaign_by_key(slug)
	if not name:
		frappe.throw("Kampanye tidak ditemukan", frappe.DoesNotExistError)
	flt = {"kampanye": name, "status": "Paid"}
	total = frappe.db.count("Donation", flt)
	rows = frappe.get_all("Donation", flt, ["donor_name", "amount", "message", "is_anonymous", "paid_at", "doa_disembunyikan"], order_by="paid_at desc", start=int(offset), limit=min(int(limit), 50))
	return {
		"donors": [
			{"donor_name": "Hamba Allah" if r.is_anonymous else r.donor_name, "amount": r.amount, "message": None if r.doa_disembunyikan else r.message, "is_anonymous": bool(r.is_anonymous), "paid_at": r.paid_at}
			for r in rows
		],
		"total": total, "hasMore": int(offset) + len(rows) < total,
	}


@frappe.whitelist(allow_guest=True)
def updates(slug):
	"""Kabar terbaru = Penyaluran yang diikat ke kampanye."""
	name = campaign_by_key(slug)
	rows = frappe.get_all("Penyaluran", {"kampanye": name}, ["slug", "title", "subtitle", "tanggal", "image_url"], order_by="tanggal desc", limit=50) if name else []
	return {"items": [feed_item(r) for r in rows]}


@frappe.whitelist(allow_guest=True)
def wakaf_status(slug):
	"""Status publik wakaf: dibuka/tidak, nazhir tujuan, dan penerusan dana. Tanpa referensi/bukti transfer (privat)."""
	from donasionline.api.donation import _wakaf_dibuka

	name = campaign_by_key(slug)
	if not name:
		frappe.throw(_("Kampanye tidak ditemukan"), frappe.DoesNotExistError)
	c = frappe.get_doc("Kampanye Donasi", name)
	if c.fund_type != "wakaf":
		return {"wakaf": False}
	titipan = not (c.wakaf_mode or "").startswith("Dikelola")
	ps = frappe.get_cached_doc("Pengaturan Donasi")
	if titipan:
		m = frappe.db.get_value("Mitra", c.mitra, ["mitra_name", "nazhir_no_bwi"], as_dict=True) if c.mitra else None
		nazhir = {"name": m.mitra_name, "noBwi": m.nazhir_no_bwi} if m and (m.nazhir_no_bwi or "").strip() else None
	else:
		nazhir = {"name": ps.org_name, "noBwi": ps.nazhir_no_bwi} if ps.nazhir_terdaftar and (ps.nazhir_no_bwi or "").strip() else None
	diterima = float(frappe.db.sql("select coalesce(sum(amount),0) from `tabDonation` where kampanye=%s and status='Paid'", name)[0][0])
	rows = frappe.get_all("Penerusan Wakaf", {"kampanye": name, "docstatus": 1}, ["tanggal", "jumlah"], order_by="tanggal desc, creation desc", limit=20)
	diteruskan = float(frappe.db.sql("select coalesce(sum(jumlah),0) from `tabPenerusan Wakaf` where kampanye=%s and docstatus=1", name)[0][0])
	return {
		"wakaf": True, "open": bool(_wakaf_dibuka(c)), "mode": "titipan" if titipan else "dikelola", "nazhir": nazhir,
		"received": diterima, "forwarded": diteruskan, "remaining": diterima - diteruskan,
		"forwards": [{"date": r.tanggal, "amount": float(r.jumlah)} for r in rows],
	}


def _lalu(t):
	"""Label waktu relatif singkat: '6 mnt lalu', '3 jam lalu', '2 hari lalu'."""
	from frappe.utils import now_datetime

	if not t:
		return ""
	d = (now_datetime() - t).total_seconds()
	if d < 3600:
		return f"{max(1, int(d // 60))} mnt lalu"
	if d < 86400:
		return f"{int(d // 3600)} jam lalu"
	return f"{int(d // 86400)} hari lalu"


@frappe.whitelist(allow_guest=True)
def teman(offset=0, limit=10, bulan=None):
	"""Halaman Teman: donasi Paid terbaru semua kampanye. Nama disamarkan, tanpa pesan/nomor (privasi).

	bulan="YYYY-MM": hanya donasi yang dibayar pada bulan itu (dipakai tombol List Donatur di halaman Laporan)."""
	from frappe.utils import add_months, get_first_day, getdate

	filters = [["status", "=", "Paid"]]
	if bulan:
		try:
			awal = get_first_day(getdate(f"{str(bulan)[:7]}-01"))
		except Exception:
			frappe.throw(_("Format bulan harus YYYY-MM"), frappe.ValidationError)
		filters += [["paid_at", ">=", f"{awal} 00:00:00"], ["paid_at", "<", f"{add_months(awal, 1)} 00:00:00"]]
	total = frappe.db.count("Donation", filters)
	rows = frappe.get_all(
		"Donation", filters=filters, fields=["donor_name", "is_anonymous", "amount", "payment_method", "paid_at", "campaign_title"],
		order_by="paid_at desc", start=max(0, int(offset)), limit=min(int(limit), 50),
	)
	return {
		"total": total,
		"rows": [
			{"name": None if r.is_anonymous else mask_name(r.donor_name), "amount": "Rp" + f"{int(r.amount or 0):,}".replace(",", "."), "method": r.payment_method or "", "when": _lalu(r.paid_at), "campaign": r.campaign_title or ""}
			for r in rows
		],
	}
