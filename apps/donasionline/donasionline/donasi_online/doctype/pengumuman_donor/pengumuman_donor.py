import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class PengumumanDonor(Document):
	@frappe.whitelist()
	def kirim(self):
		"""Kirim ke semua donor berakun (kategori info). Hanya sekali; tombol di Desk meminta konfirmasi."""
		frappe.only_for(["System Manager", "Petugas Donasi"])
		if self.dikirim_pada:
			frappe.throw(_("Pengumuman ini sudah dikirim"))
		from donasionline import notifikasi

		n = notifikasi.sebar_sekarang("info", self.judul, self.isi, self.tautan or None, f"info:{self.name}", None, "Pengumuman Donor", self.name)
		self.db_set({"dikirim_pada": now_datetime(), "jumlah_penerima": n})
		return n
