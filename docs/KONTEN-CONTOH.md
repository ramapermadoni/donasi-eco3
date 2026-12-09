# Konten contoh

`install-app` **tidak** membawa data contoh. Situs baru langsung berisi bekal minimum saja (kampanye sistem: sedekah, zakat, wakaf umum, fidyah; halaman legal; metode pembayaran; wilayah; survei; akuntansi dasar). Jurnal tetap mati sampai aturannya disetujui akuntan.

## Paket contoh (opsional, untuk demo/presentasi)

    bench --site <situs> execute donasionline.setup.demo.pasang     # pasang
    bench --site <situs> execute donasionline.setup.demo.lepas      # copot HANYA paket ini

Isi: 4 mitra fiktif, 10 program (judul diawali "[Contoh]"; satu mendekati target 91%, satu tercapai, satu tanpa target), 45 donasi (38 Paid tersebar 30 hari, 4 Pending, 2 Expired, 1 Failed), doa + amin, 5 donor (0812-0000-xxxx), 6 penyaluran, 5 artikel, 3 laporan, 3 banner, 3 video (9:16, 1:1, 16:9).

- Gambar/avatar/video dibuat sendiri (`tools/buat_aset_contoh.py`, hasil di `ui/public/contoh/`, disajikan sebagai `/contoh/...`). Lambang di zona aman tengah, aman di thumbnail 4:3 maupun detail 16:9.
- Ukuran baku: banner beranda **16:9 (1920×1080)**, gambar program/artikel 16:9 (dipotong 4:3 di kartu daftar), avatar persegi.
- Penyelenggara tiap program = mitra contoh; tanpa mitra, UI memakai merek Company Frappe.
- Penanda: judul "[Contoh]", `is_sample=1`, donasi `utm_source=demo-seed`.
- Idempoten. Jangan dipasang di produksi.

## Membersihkan

    bench --site <situs> execute donasionline.setup.konten_contoh.ringkasan
    bench --site <situs> execute donasionline.setup.konten_contoh.bersihkan                          # simulasi
    bench --site <situs> execute donasionline.setup.konten_contoh.bersihkan --kwargs "{'dry_run': 0}"  # sungguhan

Hanya baris `is_sample=1`. Kampanye contoh yang sudah punya donasi dinonaktifkan, bukan dihapus (catatan keuangan). Untuk mencopot total beserta donasinya pakai `demo.lepas`.

## Catatan

Snapshot lama situs sedekah.id (kampanye, mitra, penyaluran, artikel, video, data statis UI) sudah dihapus dari repo. UI membaca semua konten dari server (`/api/content/bundle`).
