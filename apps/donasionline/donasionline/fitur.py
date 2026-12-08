"""Saklar fitur (DocType tunggal Pengaturan Fitur). Nilai yang belum pernah disimpan memakai `bawaan`."""
import frappe


def aktif(nama, bawaan=1):
	# baca tabSingles langsung: get_single_value mengubah Check yang belum disimpan menjadi 0
	r = frappe.db.sql("select value from tabSingles where doctype='Pengaturan Fitur' and field=%s", nama)
	return bool(bawaan if not r or r[0][0] is None else int(r[0][0]))
