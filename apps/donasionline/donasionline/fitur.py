"""Saklar fitur (DocType tunggal Pengaturan Fitur). Nilai yang belum pernah disimpan dianggap NYALA (bawaan)."""
import frappe


def aktif(nama, bawaan=1):
	v = frappe.db.get_single_value("Pengaturan Fitur", nama)
	return bool(bawaan if v is None else int(v))
