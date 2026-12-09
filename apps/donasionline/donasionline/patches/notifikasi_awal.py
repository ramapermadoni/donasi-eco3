import frappe


def execute():
	"""Doa yang sudah diaminkan sebelum fitur notifikasi: buat notifikasi doa untuk yang belum dibaca (idempoten)."""
	from donasionline import notifikasi

	for (dn,) in frappe.db.sql("select distinct donation from `tabDoa Amin` where read_at is null"):
		notifikasi.aman(notifikasi.doa_sinkron, dn)
