"""Paket data contoh (opsional) untuk demo/presentasi. Tidak ikut `install-app`; pasang manual:

  bench --site <site> execute donasionline.setup.demo.pasang
  bench --site <site> execute donasionline.setup.demo.bersihkan_jurnal   (bila posting jurnal menyala saat `pasang`; jalankan SEBELUM `lepas`)
  bench --site <site> execute donasionline.setup.demo.lepas

Semua serba fiktif: lembaga, orang, nomor (0812-0000-xxxx), dan gambar/video buatan sendiri (/contoh/..., dibuat tools/buat_aset_contoh.py).
Penanda: judul diawali "[Contoh]"; baris Kampanye/Mitra/Penyaluran/Artikel/Video/Banner bertanda is_sample=1 (bisa dibersihkan
dengan setup.konten_contoh.bersihkan); donasi bertanda utm_source="demo-seed"; donor bernomor 0812-0000-xxxx. `lepas` menghapus HANYA itu.
Idempoten: `pasang` dua kali tidak menggandakan. Jurnal akuntansi mengikuti pengaturan situs (di lokal posting bisa menyala).
"""
import frappe
from frappe.utils import add_days, add_to_date, now_datetime

MARK = "demo-seed"
TANDA = "[Contoh] "
G = "/contoh/gambar/"
A = "/contoh/avatar/"
V = "/contoh/video/"

MITRA = [  # slug, nama, jenis, avatar, instagram
	("contoh-yayasan-peduli-sesama", "Yayasan Peduli Sesama (contoh)", "yayasan", "mitra-1", "pedulisesama.contoh"),
	("contoh-lazis-al-barokah", "LAZIS Al-Barokah (contoh)", "lembaga", "mitra-2", "albarokah.contoh"),
	("contoh-komunitas-berbagi-nusantara", "Komunitas Berbagi Nusantara (contoh)", "komunitas", "mitra-3", "berbaginusantara.contoh"),
	("contoh-yayasan-mata-air", "Yayasan Mata Air (contoh)", "yayasan", "mitra-4", "mataair.contoh"),
]

# slug, judul, kategori, fund_type, target, gambar, mitra(idx|None), uraian
PROGRAM = [
	("contoh-air-bersih-karang-tengah", "Air Bersih untuk Dusun Karang Tengah", "Masjid", "infak_terikat", 75000000, "program-air", 3,
		"Pembangunan sumur bor dan jaringan pipa untuk 120 keluarga yang tiap hari berjalan 2 km mengambil air."),
	("contoh-beasiswa-santri-yatim", "Beasiswa Santri Yatim TPQ Nurul Huda", "Anak Yatim", "infak_terikat", 48000000, "program-beasiswa", 0,
		"Biaya belajar, seragam, dan kitab untuk 24 santri yatim selama satu tahun ajaran."),
	("contoh-operasi-jantung-pak-darmo", "Operasi Jantung Pak Darmo", "Kesehatan", "infak_terikat", 120000000, "program-kesehatan", None,
		"Pak Darmo (52), tukang becak, butuh operasi jantung segera. Dana untuk biaya rumah sakit dan perawatan."),
	("contoh-sembako-dhuafa-ramadan", "Sembako untuk Dhuafa di Bulan Ramadan", "Anak Yatim", "infak_terikat", 30000000, "program-sembako", 1,
		"300 paket sembako untuk keluarga dhuafa dan lansia sebatang kara."),
	("contoh-renovasi-musala-al-ikhlas", "Renovasi Musala Al-Ikhlas", "Masjid", "infak_terikat", 60000000, "program-musala", 1,
		"Atap bocor dan lantai retak membuat jamaah salat di teras. Mari pulihkan musala kampung."),
	("contoh-tanggap-banjir-demak", "Tanggap Darurat Banjir Demak", "Bencana", "infak_terikat", 90000000, "program-banjir", 2,
		"Logistik, selimut, makanan siap saji, dan layanan kesehatan untuk pengungsi banjir."),
	("contoh-modal-usaha-ibu-pasar", "Modal Usaha Ibu Pedagang Pasar", "Umkm", "infak_terikat", 40000000, "program-modal", 0,
		"Modal usaha tanpa riba untuk 20 ibu pedagang pasar tradisional."),
	("contoh-mushaf-untuk-pelosok", "Mushaf untuk Pelosok Negeri", "Alquran", "infak_terikat", 25000000, "program-mushaf", 3,
		"1.000 mushaf untuk TPQ dan pesantren di daerah terpencil."),
	("contoh-sumur-bor-sukamaju", "Sumur Bor Dusun Sukamaju", "Masjid", "infak_terikat", 20000000, "program-sumur", 3,
		"Alhamdulillah, target tercapai. Pengerjaan sumur dimulai pekan ini."),
	("contoh-sedekah-subuh", "Sedekah Subuh Berbagi Nasi", "Anak Yatim", "infak_bebas", None, "program-subuh", None,
		"Program tanpa target: berbagi nasi hangat setiap subuh untuk jamaah dan warga yang membutuhkan."),
]

# indeks program -> (jumlah donasi Paid, kisaran nominal, fraksi target yang ingin dicapai)
RENCANA = {0: (6, 0.34), 1: (5, 0.55), 2: (4, 0.22), 3: (5, 0.91), 4: (4, 0.4), 5: (4, 0.48), 6: (3, 0.25), 7: (3, 0.3), 8: (3, 1.02), 9: (1, None)}

NAMA = ["Aulia R.", "Hamba Allah", "Budi Santoso", "Siti Nurhaliza", "Rahmat H.", "Dewi Lestari", "Ahmad Fauzi", "Nur Aini", "Hamba Allah", "Rizky Pratama",
	"Maya Sari", "Fajar N.", "Lina Marlina", "Hamba Allah", "Eko Prasetyo", "Putri A.", "Dian Kurnia", "Hendra W.", "Salma Zahra", "Yusuf Maulana"]
DOA = ["Semoga jadi amal jariyah yang mengalir untuk keluarga kami, aamiin.", "Ya Allah, mudahkan urusan mereka dan limpahkan keberkahan. Aamiin.",
	"Barakallah, semoga berkah untuk semua yang terlibat.", "Semoga Allah ganti dengan yang lebih baik.", "Allahumma shalli ala Muhammad. Semoga diterima amalnya.",
	"Semoga lekas diberi kemudahan dan kesembuhan, aamiin.", None, None, None, "Titip doa untuk almarhum ayah kami, semoga lapang kuburnya."]
DONOR = [("Sari Wulandari", "081200000001", "Jakarta", "Guru"), ("Bagas Ramadhan", "081200000002", "Bandung", "Insinyur"), ("Intan Permata", "081200000003", "Surabaya", "Dokter"),
	("Ilham Syah", "081200000004", "Semarang", "Wiraswasta"), ("Nabila Putri", "081200000005", "Yogyakarta", "Mahasiswa")]

ARTIKEL = [
	("contoh-memahami-zakat-penghasilan", "Memahami Zakat Penghasilan dalam 5 Menit", "Edukasi", "artikel-zakat", "Cara menghitung dan kapan menunaikannya, dengan contoh sederhana."),
	("contoh-fidyah-siapa-yang-wajib", "Fidyah: Siapa yang Wajib dan Berapa Besarnya", "Edukasi", "artikel-fidyah", "Panduan singkat fidyah bagi yang tidak mampu berpuasa."),
	("contoh-adab-berdonasi-online", "Adab dan Tips Aman Berdonasi Online", "Tips", "artikel-adab", "Cek lembaga, simpan bukti, dan niatkan karena Allah."),
	("contoh-cara-membaca-laporan", "Cara Membaca Laporan Penyaluran Donasi", "Transparansi", "artikel-laporan", "Apa saja yang perlu dilihat agar yakin donasimu sampai."),
	("contoh-kabar-sumur-pertama", "Kabar dari Lapangan: Sumur Pertama Mengalir", "Kabar", "artikel-kabar", "Cerita warga yang kini tidak lagi berjalan jauh untuk air bersih."),
]
PENYALURAN = [  # slug, judul, indeks program, tanggal mundur (hari), lokasi
	("contoh-salur-sumur-sukamaju", "Pengeboran Sumur Dusun Sukamaju Dimulai", 8, 6, "Sukamaju"),
	("contoh-salur-sembako-ramadan", "Penyaluran 150 Paket Sembako Tahap 1", 3, 12, "Kec. Gunungpati"),
	("contoh-salur-beasiswa-semester", "Beasiswa Semester Ganjil untuk 24 Santri", 1, 20, "TPQ Nurul Huda"),
	("contoh-salur-banjir-logistik", "Logistik Pertama untuk Pengungsi Banjir", 5, 9, "Demak"),
	("contoh-salur-modal-ibu-pasar", "Modal Usaha Diserahkan ke 8 Ibu Pedagang", 6, 15, "Pasar Johar"),
	("contoh-salur-musala-atap", "Perbaikan Atap Musala Selesai", 4, 25, "Kampung Kauman"),
]
BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def _laporan_bulanan():
	"""Tiga laporan contoh: bulan ini dan dua bulan sebelumnya (periode nyata, supaya tombol List Donatur menampilkan donatur bulan itu)."""
	from frappe.utils import add_months, getdate, nowdate

	awal = getdate(nowdate()).replace(day=1)
	return [(f"[Contoh] Laporan donasi {BULAN_ID[m.month - 1]} {m.year}", m) for m in (add_months(awal, -2), add_months(awal, -1), awal)]
BANNER = [("banner-1", "[Contoh] Berbagi itu mudah", "/campaigns"), ("banner-2", "[Contoh] Tunaikan zakat", "/zakat"), ("banner-3", "[Contoh] Mushaf untuk pelosok", "/campaigns/contoh-mushaf-untuk-pelosok")]
VIDEO = [("tegak", 0, "[Contoh] Air bersih untuk Dusun Karang Tengah"), ("persegi", 1, "[Contoh] Beasiswa santri yatim"), ("mendatar", 3, "[Contoh] Sembako untuk dhuafa Ramadan")]


def _donasi_demo():
	return frappe.get_all("Donation", {"utm_source": MARK}, pluck="name")


def _ada(dt, filt):
	return frappe.db.exists(dt, filt)


def _program():
	co = frappe.get_single("Pengaturan Donasi").company
	return frappe.db.get_value("Cost Center", {"company": co, "cost_center_name": "Umum"})


def pasang(commit=1, donasi=True):
	"""Pasang paket contoh (donasi=False: hanya katalog tanpa donasi/donor, dipakai lingkungan tes). Pada situs yang sudah dibersihkan pemilik (konten_contoh_dibersihkan=1) tetap dipasang: ini perintah eksplisit."""
	from donasionline import notifikasi
	from donasionline.api import donation

	prev, prev_imp = frappe.session.user, frappe.flags.in_import
	frappe.set_user("Administrator")
	frappe.flags.in_import = True
	try:
		prog = _program()
		mitra_nm = []
		for slug, nama, jenis, av, ig in MITRA:
			if not _ada("Mitra", {"slug": slug}):
				frappe.get_doc({"doctype": "Mitra", "slug": slug, "mitra_name": nama, "mitra_type": jenis, "avatar_url": A + av + ".webp", "instagram": ig, "verified": 1, "is_sample": 1}).insert(ignore_permissions=True)
			mitra_nm.append(slug)
		donors = []
		for nama, hp, kota, kerja in DONOR if donasi else []:
			n = frappe.db.get_value("Donor", {"phone": hp})
			if not n:
				n = frappe.get_doc({"doctype": "Donor", "full_name": nama, "phone": hp, "city": kota, "job": kerja, "source": MARK}).insert(ignore_permissions=True).name
			donors.append(n)
		kamp = []
		for i, (slug, judul, kat, ft, target, gambar, m, uraian) in enumerate(PROGRAM):
			if not _ada("Kampanye Donasi", {"slug": slug}):
				org = MITRA[m] if m is not None else None
				frappe.get_doc({
					"doctype": "Kampanye Donasi", "kode_kampanye": slug, "nama_kampanye": TANDA + judul, "title": TANDA + judul, "slug": slug, "fund_type": ft, "category": kat,
					"program": prog, "target_amount": target, "image_url": G + gambar + ".webp", "status": "aktif", "is_active": 1, "is_sample": 1,
					"description": f"<p>{uraian}</p><p><em>Ini data contoh untuk demonstrasi, bukan program nyata.</em></p>",
					"mitra": mitra_nm[m] if m is not None else None, "organizer_name": org[1] if org else None, "organizer_avatar": A + org[3] + ".webp" if org else None,
					"is_featured": 1 if i == 0 else 0, "featured_excerpt": uraian if i == 0 else None, "home_rank": i + 1 if i < 8 else None,
				}).insert(ignore_permissions=True)
			kamp.append(slug)
		if donasi and not _donasi_demo():
			_donasi(kamp, donors, donation, notifikasi)
		_konten(kamp, laporan=donasi)
		if commit:
			frappe.db.commit()
	finally:
		frappe.flags.in_import = prev_imp
		frappe.set_user(prev)
	return ringkas()


def _donasi(kamp, donors, donation, notifikasi):
	"""~45 donasi: 38 Paid tersebar 85 hari (mencakup tiga bulan laporan) (sesuai fraksi target), 4 Pending, 2 Expired, 1 Failed."""
	n_nama = 0
	paid = []
	for i, slug in enumerate(kamp):
		jml, frak = RENCANA[i]
		target = PROGRAM[i][4]
		for k in range(jml):
			if frak is None:
				nominal = 50000
			elif k < jml - 1:
				nominal = int(target * frak / jml / 10000) * 10000 or 10000
			else:
				nominal = max(10000, int(target * frak) - (jml - 1) * (int(target * frak / jml / 10000) * 10000 or 10000))
				nominal = int(nominal / 10000) * 10000 or 10000
			paid.append((slug, nominal, k))
	for j, (slug, nominal, k) in enumerate(paid):
		nama = NAMA[n_nama % len(NAMA)]
		pesan = DOA[n_nama % len(DOA)]
		n_nama += 1
		r = donation.create(campaign_id=slug, amount=nominal, donor_name=nama, message=pesan, utm_source=MARK)
		d = frappe.get_doc("Donation", {"gateway_order_id": r["donation_id"]})
		if j % 3 == 0:
			d.db_set("donor", donors[j // 3 % len(donors)])
			d.reload()
		d.mark_paid()
		d.db_set("paid_at", add_to_date(now_datetime(), days=-(j * 84 // max(1, len(paid) - 1)), hours=-(j % 7)))
		if pesan and j % 2 == 0:  # amin dari beberapa donor
			for a in range(1 + j % 4):
				frappe.get_doc({"doctype": "Doa Amin", "donation": d.name, "actor": f"contoh-{a}-{j}", "actor_name": "Donatur", "delta": 1}).insert(ignore_permissions=True)
			d.db_set("amin_count", 1 + j % 4)
	status = [("Pending", 3), ("Pending", 7), ("Pending", 1), ("Pending", 5), ("Expired", 0), ("Expired", 2), ("Failed", 4)]
	for s, idx in status:
		r = donation.create(campaign_id=kamp[idx], amount=100000, donor_name="Donatur Contoh", utm_source=MARK)
		d = frappe.get_doc("Donation", {"gateway_order_id": r["donation_id"]})
		if s == "Pending":
			d.db_set("donor", donors[idx % len(donors)])
			d.reload()
			notifikasi.aman(notifikasi.transaksi, d)
		else:
			d.db_set({"status": s, "expired_at": add_days(now_datetime(), -1)})


def _konten(kamp, laporan=True):
	tgl = frappe.utils.nowdate
	for slug, judul, idx, hari, lokasi in PENYALURAN:
		if not _ada("Penyaluran", {"slug": slug}):
			frappe.get_doc({"doctype": "Penyaluran", "slug": slug, "title": TANDA + judul, "subtitle": "Data contoh untuk demonstrasi.", "tanggal": add_days(tgl(), -hari), "category": PROGRAM[idx][2],
				"image_url": G + PROGRAM[idx][5] + ".webp", "location": lokasi, "program": TANDA + PROGRAM[idx][1], "kampanye": kamp[idx], "is_sample": 1,
				"description": f"<p>{judul}. Seluruh isi halaman ini adalah contoh fiktif.</p>"}).insert(ignore_permissions=True)
	for i, (slug, judul, kat, gambar, ringkas_) in enumerate(ARTIKEL):
		if not _ada("Artikel", {"slug": slug}):
			frappe.get_doc({"doctype": "Artikel", "slug": slug, "title": TANDA + judul, "excerpt": ringkas_, "category": kat, "image_url": G + gambar + ".webp", "tanggal": add_days(tgl(), -(i * 4 + 1)),
				"author": "Redaksi (contoh)", "is_sample": 1, "body_html": f"<p>{ringkas_}</p><p>Artikel ini contoh untuk demonstrasi; tulis isi aslimu di Desk.</p>",
				"related": "\n".join(a[0] for a in ARTIKEL if a[0] != slug)[:300]}).insert(ignore_permissions=True)
	if laporan:
		daftar = _laporan_bulanan()
		for lama in frappe.get_all("Laporan Donasi", {"judul": ["like", TANDA + "Laporan donasi%"]}, pluck="name"):
			if frappe.db.get_value("Laporan Donasi", lama, "judul") not in {j for j, _ in daftar}:
				frappe.delete_doc("Laporan Donasi", lama, force=1, ignore_permissions=True)  # entri paket lama (judul bulan lain)
		for j, m in daftar:
			# url_laporan: PDF contoh (ui/public/contoh/laporan/<bulan>.pdf). url_donatur dikosongkan: tombol List Donatur menampilkan donatur bulan itu (kolom periode)
			vals = {"periode": m, "url_laporan": f"/contoh/laporan/{BULAN_ID[m.month - 1].lower()}.pdf", "url_donatur": None}
			if not _ada("Laporan Donasi", {"judul": j}):
				frappe.get_doc({"doctype": "Laporan Donasi", "judul": j, **vals}).insert(ignore_permissions=True)
			else:
				frappe.db.set_value("Laporan Donasi", {"judul": j}, vals)
	for i, (g, alt, href) in enumerate(BANNER):
		src = G + g + ".webp"
		if not _ada("Banner", {"src": src}):
			frappe.get_doc({"doctype": "Banner", "src": src, "href": href, "alt": alt, "sort_order": i, "enabled": 1, "is_sample": 1}).insert(ignore_permissions=True)
	for i, (f, idx, cap) in enumerate(VIDEO):
		src = V + f + ".mp4"
		if not _ada("Video Donasi", {"src": src}):
			frappe.get_doc({"doctype": "Video Donasi", "src": src, "poster": V + f + ".webp", "kampanye": kamp[idx], "caption": cap, "likes": str(120 + i * 37), "comments": str(9 + i * 4),
				"is_latest": 1 if i == 0 else 0, "sort_order": i, "is_sample": 1}).insert(ignore_permissions=True)


def ringkas():
	return {"mitra": frappe.db.count("Mitra", {"slug": ["like", "contoh-%"]}), "kampanye": frappe.db.count("Kampanye Donasi", {"slug": ["like", "contoh-%"]}), "donasi": len(_donasi_demo()),
		"penyaluran": frappe.db.count("Penyaluran", {"slug": ["like", "contoh-%"]}), "artikel": frappe.db.count("Artikel", {"slug": ["like", "contoh-%"]}),
		"donor": frappe.db.count("Donor", {"source": MARK}), "video": frappe.db.count("Video Donasi", {"src": ["like", V + "%"]})}


def lepas(commit=1):
	"""Hapus HANYA paket contoh ini (donasi bertanda, kampanye/mitra/penyaluran/artikel/video/banner contoh, donor 0812-0000-xxxx, laporan [Contoh])."""
	for n in _donasi_demo():
		for dt in ("Doa Amin", "Permintaan Pembayaran", "Notifikasi Donor"):
			fld = "ref_name" if dt == "Notifikasi Donor" else "donation"
			for a in frappe.get_all(dt, {fld: n}, pluck="name"):
				frappe.delete_doc(dt, a, force=1, ignore_permissions=True)
		frappe.delete_doc("Donation", n, force=1, ignore_permissions=True)
	for dt, filt in (("Video Donasi", {"src": ["like", V + "%"]}), ("Banner", {"src": ["like", G + "banner-%"]}), ("Penyaluran", {"slug": ["like", "contoh-%"]}), ("Artikel", {"slug": ["like", "contoh-%"]}),
		("Laporan Donasi", {"judul": ["like", "[Contoh]%"]}), ("Kampanye Donasi", {"slug": ["like", "contoh-%"]}), ("Mitra", {"slug": ["like", "contoh-%"]})):
		for n in frappe.get_all(dt, filt, pluck="name"):
			frappe.delete_doc(dt, n, force=1, ignore_permissions=True)
	for n in frappe.get_all("Donor", {"source": MARK}, pluck="name"):
		for a in frappe.get_all("Notifikasi Donor", {"donor": n}, pluck="name"):
			frappe.delete_doc("Notifikasi Donor", a, force=1, ignore_permissions=True)
		frappe.delete_doc("Donor", n, force=1, ignore_permissions=True)
	if commit:
		frappe.db.commit()
	return ringkas()


def bersihkan_jurnal(simulasi=1, commit=1):
	"""Batalkan lalu hapus HANYA Journal Entry yang lahir dari donasi contoh (utm_source="demo-seed"). Jalankan SEBELUM `lepas`.

	Urutan: E5 (settlement) -> E4 (fee) -> E3 (hak amil) -> E2 (penerimaan). Tautan je_* di donasi dikosongkan dulu (Link menahan Cancel).
	Settlement yang memuat donasi asli (bukan contoh) DILEWATI, tidak disentuh. Bawaan simulasi=1: hanya melaporkan.
	  bench --site <site> execute donasionline.setup.demo.bersihkan_jurnal                              (simulasi)
	  bench --site <site> execute donasionline.setup.demo.bersihkan_jurnal --kwargs '{"simulasi": 0}'  (sungguhan)
	"""
	simulasi = int(simulasi)
	dons = frappe.get_all("Donation", {"utm_source": MARK}, ["name", "settlement_id"])
	nama = {d.name for d in dons}
	lewati, lewat_sid, urut = [], set(), {"SETTLE": [], "FEE": [], "AMIL": [], "RECEIPT": []}
	for sid in sorted({d.settlement_id for d in dons if d.settlement_id}):
		anggota = set(frappe.get_all("Donation", {"settlement_id": sid}, pluck="name"))
		if anggota - nama:
			lewati.append(f"{sid}: settlement memuat donasi asli; jurnalnya dan jurnal donasi di dalamnya tidak disentuh")
			lewat_sid.add(sid)
			continue
		je = frappe.db.get_value("Journal Entry", {"donation_ref": f"{sid}:SETTLE"})
		if je:
			urut["SETTLE"].append(je)
	dons = [d for d in dons if d.settlement_id not in lewat_sid]
	for d in dons:
		for jenis in ("FEE", "AMIL", "RECEIPT"):
			je = frappe.db.get_value("Journal Entry", {"donation_ref": f"{d.name}:{jenis}"})
			if je:
				urut[jenis].append(je)
	jurnal = [je for jenis in ("SETTLE", "FEE", "AMIL", "RECEIPT") for je in urut[jenis]]
	hasil = {"simulasi": bool(simulasi), "jurnal": jurnal, "dilewati": lewati, "dihapus": 0}
	if simulasi or not jurnal:
		return hasil
	for n in (d.name for d in dons):
		frappe.db.set_value("Donation", n, {"je_receipt": None, "je_amil": None, "je_fee": None, "fee_status": "", "settled": 0, "settlement_id": None}, update_modified=False)
	for je in jurnal:
		doc = frappe.get_doc("Journal Entry", je)
		if doc.docstatus == 1:
			doc.flags.ignore_permissions = True
			doc.cancel()
		frappe.delete_doc("Journal Entry", je, force=1, ignore_permissions=True)
		for dt in ("GL Entry", "Payment Ledger Entry"):
			frappe.db.delete(dt, {"voucher_no": je})
		hasil["dihapus"] += 1
	if commit:
		frappe.db.commit()
	return hasil
