"""Merek tampilan (logo, favicon, nama) yang mengikuti pengaturan Frappe/ERPNext, bukan berkas tetap di UI.

Urutan logo : Website Settings.app_logo -> Navbar Settings.app_logo -> Company.company_logo -> (kosong: UI memakai logo bawaan)
Favicon     : Website Settings.favicon -> logo di atas -> (kosong: UI memakai ikon bawaan)
Nama        : Company.company_name (Pengaturan Donasi.company) -> Pengaturan Donasi.org_name -> "Donasi"
`custom` = true bila logo berasal dari pengaturan (UI menampilkan logo + nama; bila false UI menampilkan logo kata bawaan).
"""
import frappe

NAMA_BAWAAN = "Donasi"


def ambil():
	g = frappe.db.get_single_value
	company = g("Pengaturan Donasi", "company")
	nama_co, logo_co = (frappe.db.get_value("Company", company, ["company_name", "company_logo"]) if company else None) or (None, None)
	logo = g("Website Settings", "app_logo") or g("Navbar Settings", "app_logo") or logo_co or None
	favicon = g("Website Settings", "favicon") or logo
	return {"name": nama_co or g("Pengaturan Donasi", "org_name") or NAMA_BAWAAN, "logo": logo, "favicon": favicon, "custom": bool(logo)}


def penyelenggara(kampanye):
	"""Penyelenggara program untuk tampilan (mis. overlay video): {name, avatar, verified} atau None bila tak diisi.
	Kosong -> UI memakai merek platform (ambil()), yang dianggap terverifikasi karena pemilik platform."""
	if not kampanye:
		return None
	c = frappe.db.get_value("Kampanye Donasi", kampanye, ["organizer_name", "organizer_avatar", "mitra"], as_dict=True)
	if not c:
		return None
	m = frappe.db.get_value("Mitra", c.mitra, ["mitra_name", "avatar_url", "verified"], as_dict=True) if c.mitra else None
	nama = c.organizer_name or (m and m.mitra_name)
	if not nama:
		return None
	return {"name": nama, "avatar": c.organizer_avatar or (m and m.avatar_url) or None, "verified": bool(m and m.verified)}
