import frappe


def execute():
	"""Kampanye tanpa program (atau program milik Company lain) diarahkan ke Cost Center "Umum" Company Pengaturan Donasi."""
	co = frappe.db.get_single_value("Pengaturan Donasi", "company")
	umum = co and frappe.db.get_value("Cost Center", {"company": co, "cost_center_name": "Umum", "is_group": 0})
	if not umum:
		return
	for k in frappe.get_all("Kampanye Donasi", fields=["name", "program"]):
		if not k.program or frappe.db.get_value("Cost Center", k.program, "company") != co:
			frappe.db.set_value("Kampanye Donasi", k.name, "program", umum, update_modified=False)
