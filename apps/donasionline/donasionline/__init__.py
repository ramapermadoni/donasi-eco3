__version__ = "0.1.0"


PERAN_DESK = ("System Manager", "Petugas Donasi", "Akuntan Donasi")


def check_app_permission():
	"""Kartu aplikasi hanya tampil bagi pengguna Desk yang berperan di donasi (donor tidak punya akses Desk)."""
	import frappe

	return bool(set(frappe.get_roles()) & set(PERAN_DESK))
