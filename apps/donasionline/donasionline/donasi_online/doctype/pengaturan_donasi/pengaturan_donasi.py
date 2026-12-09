import frappe
from frappe import _
from frappe.model.document import Document


class PengaturanDonasi(Document):
	def validate(self):
		"""Penyedia yang dipilih harus punya kuncinya (jangan sampai pembayaran gagal diam-diam di produksi)."""
		pg = self.payment_gateway
		if pg == "Xendit":
			if not self.get_password("xendit_secret_key", raise_exception=False):
				frappe.throw(_("Isi Secret API key Xendit terlebih dahulu."))
			if not self.get_password("xendit_callback_token", raise_exception=False):
				frappe.msgprint(_("Callback verification token Xendit belum diisi: notifikasi bayar dari Xendit akan ditolak (status hanya terbarui lewat pengecekan berkala)."), indicator="orange", alert=True)
		elif pg == "Pivot":
			if not (self.pivot_client_id and self.get_password("pivot_client_secret", raise_exception=False)):
				frappe.throw(_("Isi Client ID dan Client Secret Pivot terlebih dahulu."))
			if not (self.pivot_split_merchant_id or "").strip():
				frappe.msgprint(_("ID merchant akun utama (tujuan split) belum diisi: dana tidak akan dipecah ke perusahaan."), indicator="orange", alert=True)
		elif pg == "Midtrans":
			if not (self.get_password("midtrans_server_key", raise_exception=False) or frappe.local.conf.get("midtrans_server_key")):
				frappe.throw(_("Isi Server key Midtrans (atau midtrans_server_key di site_config) terlebih dahulu."))
