"""Pencatatan settlement (E5) dari Desk: pencairan dana penyedia (Xendit/Pivot) ke bank.

Hanya untuk petugas keuangan. Memakai journals.settle (per Dana: Dr Bank / Cr Clearing). PROVISIONAL (aturan jurnal belum disahkan akuntan).
Jumlah yang masuk bank = pokok - hak amil + (hak amil - fee) = pokok - fee; cocokkan dengan mutasi rekening/dashboard penyedia."""
import frappe
from frappe import _
from frappe.utils import getdate, nowdate

PERAN = ("System Manager", "Accounts Manager")


def _daftar(donations):
	names = frappe.parse_json(donations) if isinstance(donations, str) else list(donations or [])
	if not names:
		frappe.throw(_("Pilih minimal satu donasi."))
	return names


@frappe.whitelist()
def ringkas(donations, gateway="Lainnya"):
	"""Pratinjau: berapa yang seharusnya masuk bank untuk donasi terpilih (belum memposting apa pun)."""
	frappe.only_for(PERAN)
	from donasionline import journals as J

	s = J.settings()
	total, fee, n = 0, 0, 0
	for name in _daftar(donations):
		d = frappe.get_doc("Donation", name)
		if d.status != "Paid" or d.settled or (d.gateway or "Midtrans") != gateway:
			continue
		n += 1
		total += float(d.amount or 0)
		fee += float(d.fee or 0)
	return {"jumlah_donasi": n, "pokok": total, "fee": fee, "masuk_bank": total - fee, "dilewati": len(_daftar(donations)) - n}


@frappe.whitelist(methods=["POST"])
def catat(donations, settlement_id, tanggal=None, gateway="Lainnya"):
	"""Posting E5 untuk donasi terpilih. Donasi yang bukan Paid / sudah Settled / beda gateway ditolak (tidak dilewati diam-diam)."""
	frappe.only_for(PERAN)
	from donasionline import journals as J

	settlement_id = (settlement_id or "").strip()
	if not settlement_id:
		frappe.throw(_("ID settlement wajib diisi (mis. nomor referensi pencairan)."))
	names = _daftar(donations)
	for name in names:
		d = frappe.get_doc("Donation", name)
		if d.status != "Paid":
			frappe.throw(_("{0} belum Paid.").format(name))
		if (d.gateway or "Midtrans") != gateway:
			frappe.throw(_("{0} memakai gateway {1}, bukan {2}.").format(name, d.gateway, gateway))
	try:
		je = J.settle(settlement_id, names, getdate(tanggal or nowdate()), gateway=gateway)
	except J.PostingBlocked as e:
		frappe.throw(str(e))
	return {"journal_entry": je, "jumlah_donasi": len(names), **ringkas_setelah(names)}


def ringkas_setelah(names):
	total = sum(float(frappe.db.get_value("Donation", n, "amount") or 0) for n in names)
	fee = sum(float(frappe.db.get_value("Donation", n, "fee") or 0) for n in names)
	return {"pokok": total, "fee": fee, "masuk_bank": total - fee}
