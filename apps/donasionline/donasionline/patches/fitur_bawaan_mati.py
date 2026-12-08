import frappe


def execute():
	"""Keputusan pemilik 2026-12-08: Turnstile, Quran Jar, Sedekah Rutin, dan Jejak Kebaikan mati secara bawaan."""
	frappe.reload_doc("donasi_online", "doctype", "pengaturan_fitur")
	frappe.db.set_single_value("Pengaturan Fitur", {"turnstile_aktif": 0, "quran_jar_aktif": 0, "sedekah_rutin_aktif": 0, "jejak_kebaikan_aktif": 0})
