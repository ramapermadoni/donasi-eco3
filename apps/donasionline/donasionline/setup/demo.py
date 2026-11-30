"""Data demo (untuk presentasi): nazhir contoh, kampanye wakaf titipan, donasi Paid berdoa, penerusan ke nazhir.

  bench --site <site> execute donasionline.setup.demo.pasang
  bench --site <site> execute donasionline.setup.demo.lepas

Semua data demo diberi penanda (slug "demo-", utm_source "demo-seed") sehingga `lepas` menghapus HANYA itu.
Nomor BWI contoh ("DEMO-0001") BUKAN nomor nyata: jangan dipakai di produksi. Idempoten: `pasang` dua kali tidak menggandakan.
"""
import frappe
from frappe.utils import add_days, now_datetime, today

SLUG_MITRA = "demo-nazhir"
SLUG_WAKAF = "demo-wakaf-sumur-desa"
MARK = "demo-seed"

DOA = [
	("Aulia R.", 150000, "Semoga sumur ini menjadi amal jariyah yang mengalir untuk keluarga kami, aamiin."),
	("Hamba Allah", 50000, "Ya Allah, mudahkan urusan kami dan sembuhkan ibu kami. Aamiin."),
	("Budi Santoso", 250000, "Barakallah, semoga berkah untuk seluruh warga desa."),
	("Siti Nurhaliza", 100000, "Semoga Allah ganti dengan yang lebih baik dan limpahkan keberkahan."),
	("Rahmat H.", 75000, "Allahumma shalli ala Muhammad. Semoga diterima amalnya."),
	("Dewi Lestari", 300000, None),
]


def _donasi_demo():
	return frappe.get_all("Donation", {"utm_source": MARK}, pluck="name")


def pasang(commit=1):
	from donasionline.api import donation

	prev = frappe.session.user
	frappe.set_user("Administrator")  # bukan Guest: tanpa tantangan anti-bot
	try:
		if not frappe.db.exists("Mitra", {"slug": SLUG_MITRA}):
			frappe.get_doc({"doctype": "Mitra", "slug": SLUG_MITRA, "mitra_name": "Nazhir Demo (contoh)", "mitra_type": "nazhir", "nazhir_no_bwi": "DEMO-0001", "verified": 1}).insert(ignore_permissions=True)
		mitra = frappe.db.get_value("Mitra", {"slug": SLUG_MITRA})
		if not frappe.db.exists("Kampanye Donasi", {"slug": SLUG_WAKAF}):
			prog = frappe.db.get_value("Kampanye Donasi", {"fund_type": "wakaf"}, "program")
			frappe.get_doc({
				"doctype": "Kampanye Donasi", "kode_kampanye": "DEMO-WAKAF-SUMUR", "nama_kampanye": "Wakaf Sumur Desa (DEMO)", "title": "Wakaf Sumur Desa (DEMO)", "slug": SLUG_WAKAF,
				"fund_type": "wakaf", "wakaf_mode": "Titipan ke nazhir mitra", "mitra": mitra, "program": prog, "target_amount": 5000000, "is_active": 1, "status": "aktif",
				"description": "<p>Data contoh untuk demonstrasi: wakaf sumur air bersih. Dana dititipkan lalu diteruskan ke nazhir terdaftar.</p>",
			}).insert(ignore_permissions=True)
		if not _donasi_demo():
			for i, (nama, jumlah, pesan) in enumerate(DOA):
				r = donation.create(campaign_id=SLUG_WAKAF, amount=jumlah, donor_name=nama, message=pesan, utm_source=MARK)
				d = frappe.get_doc("Donation", {"gateway_order_id": r["donation_id"]})
				d.db_set("expired_at", add_days(now_datetime(), 1))
				d.mark_paid()
				d.db_set("paid_at", add_days(now_datetime(), -(len(DOA) - i)))
			camp = frappe.db.get_value("Kampanye Donasi", {"slug": SLUG_WAKAF})
			from donasionline.donasi_online.doctype.penerusan_wakaf.penerusan_wakaf import saldo_titipan

			kirim = int(saldo_titipan(camp) * 0.4)
			p = frappe.get_doc({"doctype": "Penerusan Wakaf", "kampanye": camp, "tanggal": today(), "jumlah": kirim, "referensi_transfer": "DEMO-TRX-0001", "catatan": "Contoh penerusan (demo)"})
			p.insert(ignore_permissions=True)
			p.submit()
		if commit:
			frappe.db.commit()
	finally:
		frappe.set_user(prev)
	return ringkas()


def ringkas():
	camp = frappe.db.get_value("Kampanye Donasi", {"slug": SLUG_WAKAF})
	return {"mitra": bool(frappe.db.exists("Mitra", {"slug": SLUG_MITRA})), "kampanye": camp, "donasi": len(_donasi_demo())}


def lepas(commit=1):
	"""Hapus data demo (donasi dan penerusan demo, kampanye, mitra). Tidak menyentuh data lain."""
	camp = frappe.db.get_value("Kampanye Donasi", {"slug": SLUG_WAKAF})
	if camp:
		for n in frappe.get_all("Penerusan Wakaf", {"kampanye": camp}, pluck="name"):
			d = frappe.get_doc("Penerusan Wakaf", n)
			if d.docstatus == 1:
				d.cancel()
			frappe.delete_doc("Penerusan Wakaf", n, force=1, ignore_permissions=True)
	for n in _donasi_demo():
		for a in frappe.get_all("Doa Amin", {"donation": n}, pluck="name"):
			frappe.delete_doc("Doa Amin", a, force=1, ignore_permissions=True)
		for pr in frappe.get_all("Permintaan Pembayaran", {"donation": n}, pluck="name"):
			frappe.delete_doc("Permintaan Pembayaran", pr, force=1, ignore_permissions=True)
		frappe.delete_doc("Donation", n, force=1, ignore_permissions=True)
	if camp:
		frappe.delete_doc("Kampanye Donasi", camp, force=1, ignore_permissions=True)
	m = frappe.db.get_value("Mitra", {"slug": SLUG_MITRA})
	if m:
		frappe.delete_doc("Mitra", m, force=1, ignore_permissions=True)
	if commit:
		frappe.db.commit()
	return ringkas()
