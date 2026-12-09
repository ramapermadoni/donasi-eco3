import frappe


def after_install():
	"""Situs baru langsung bisa menerima donasi: fondasi akuntansi (Company, dana, dimensi, akun bawaan), metode pembayaran, wilayah,
	kampanye sistem (sedekah umum, zakat, wakaf umum, fidyah), halaman legal, butir survei.

	TANPA konten contoh/dummy: UI membaca konten dari server (konten_contoh_dibersihkan=1). Pencatatan jurnal tetap MATI sampai pemilik
	menyalakannya (aturan akuntansi masih PROVISIONAL, belum disetujui akuntan). Idempoten.
	Konten contoh opsional: bench --site <site> execute donasionline.setup.demo.pasang (lihat docs/DEPLOY.md).
	"""
	from donasionline.setup import import_snapshot, seed

	seed.run()
	import_snapshot.run_dasar()
	from donasionline.setup import pivot_bawaan

	pivot_bawaan.isi()  # tarif/opsi Pivot tampil sama dengan yang dipakai
	frappe.db.set_single_value("Pengaturan Donasi", "konten_contoh_dibersihkan", 1)
	frappe.db.commit()
