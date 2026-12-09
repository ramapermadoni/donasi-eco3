"""Isi nilai bawaan tarif/opsi Pivot ke Pengaturan Donasi.

Singles yang belum pernah disimpan tidak menerapkan `default` di form (tampil 0/kosong), padahal kode memakai nilai bawaan.
Fungsi ini menuliskan nilai bawaan itu sungguhan agar yang tampil di Desk = yang dipakai. Tidak menimpa isian yang sudah diubah pemilik
(kosong, atau 0 pada tarif yang tak mungkin 0, dianggap belum diisi). Idempoten."""
import frappe

# boleh bernilai 0 secara sah: jangan dianggap "belum diisi"
BOLEH_NOL = {"margin_minimum", "platform_fee_flat", "platform_fee_percent"}
DIISI = ("pivot_", "fee_penanggung", "biaya_kelipatan", "margin_minimum", "platform_fee_")
# bukan tarif/opsi (kredensial dan identitas) dibiarkan kosong
LEWAT = {"pivot_client_id", "pivot_client_secret", "pivot_split_merchant_id", "pivot_va_name", "pivot_environment"}


def isi():
	meta = frappe.get_meta("Pengaturan Donasi")
	diisi = []
	for f in meta.fields:
		if not f.fieldname.startswith(DIISI) or f.fieldname in LEWAT or f.default in (None, ""):
			continue
		if f.fieldtype in ("Section Break", "Column Break", "Password"):
			continue
		sekarang = frappe.db.get_single_value("Pengaturan Donasi", f.fieldname)
		kosong = sekarang in (None, "") or (f.fieldtype in ("Int", "Float", "Currency") and not sekarang and f.fieldname not in BOLEH_NOL)
		if kosong:
			frappe.db.set_single_value("Pengaturan Donasi", f.fieldname, f.default)
			diisi.append(f.fieldname)
	if diisi:
		frappe.clear_document_cache("Pengaturan Donasi", "Pengaturan Donasi")
	return diisi
