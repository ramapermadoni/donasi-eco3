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

## Paket contoh dan jurnal akuntansi

`demo.pasang` membuat donasi contoh lalu memanggil `mark_paid()`. Jadi bila **Aktifkan posting jurnal otomatis** menyala di Pengaturan Donasi, **Journal Entry sungguhan ikut terbentuk** (E2 penerimaan, E3 hak amil, E4 fee, E5 settlement bila dicatat). Bila posting mati, tidak ada jurnal.

- `demo.lepas` **tidak menyentuh** Journal Entry dan **tidak mengubah** saklar posting. Donasi contoh terhapus, jurnalnya tertinggal tanpa donasi asal.
- Seed (`install.after_install` / `seed.run`) selalu menyetel `posting_enabled = 0`. Setelah menjalankan ulang seed, nyalakan lagi bila perlu.

### Review jurnal oleh akuntan, lalu bersihkan

1. Nyalakan posting, lalu `demo.pasang`. Akuntan meninjau jurnal di Desk.
2. Selesai review, **sebelum** `lepas`:

        bench --site <situs> execute donasionline.setup.demo.bersihkan_jurnal                              # simulasi: hanya daftar
        bench --site <situs> execute donasionline.setup.demo.bersihkan_jurnal --kwargs "{'simulasi': 0}"  # sungguhan

3. Lalu `demo.lepas` (copot data contoh), dan matikan posting lagi bila belum waktunya.

`bersihkan_jurnal` hanya menyentuh jurnal dari donasi bertanda `utm_source=demo-seed`. Urutannya E5, E4, E3, E2: tautan `je_*` di donasi dikosongkan, jurnal di-Cancel lalu dihapus (beserta GL Entry sisa). Settlement yang memuat donasi asli **dilewati** (dilaporkan di hasil, tidak disentuh). Bawaannya simulasi.

Catatan: penomoran Journal Entry yang sudah terpakai tidak kembali (ada celah nomor), dan log perubahan/dokumen terhapus tetap ada sebagai jejak audit. Cancel ditolak bila periode akuntansinya sudah ditutup. Bila pembukuan akan dipakai resmi, lebih bersih mereview di situs percobaan terpisah.

## Laporan contoh dan tombol List Donatur

Halaman Laporan situs punya dua tombol per laporan:

- **Laporan**: membuka `URL Laporan`. Data contoh memakai PDF fiktif di `/contoh/laporan/<bulan>.pdf` (12 berkas; dibuat `tools/buat_laporan_contoh.py`, ikut build UI).
- **List Donatur**: bila `URL Donatur` diisi, membuka tautan itu. Bila **kosong** dan kolom **Periode** terisi, membuka *bottom sheet* berisi **donatur pada bulan itu** (donasi Paid dengan `paid_at` di bulan tersebut; nama disamarkan, tanpa pesan/nomor; dimuat bertahap). Tanpa keduanya, tombol tidak tampil.

Data contoh membuat tiga laporan: bulan ini dan dua bulan sebelumnya (judul memuat bulan dan tahun, Periode terisi, URL Donatur kosong), dan donasi contoh tersebar sekitar 85 hari agar tiap bulan ada isinya. Menjalankan `pasang` ulang memperbaiki laporan contoh lama dan mengganti yang berjudul bulan lain. Endpoint: `GET /api/teman?bulan=YYYY-MM` (format salah ditolak). Kolom baru Periode butuh `bench --site <situs> migrate`.

