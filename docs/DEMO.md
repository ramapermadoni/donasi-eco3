# Panduan Demo

Aplikasi: http://localhost:8082 (stack Docker `donasi-eco3` harus menyala: `docker compose up -d`, lalu `docker compose restart frontend` bila 502).
Desk petugas: http://localhost:8082/desk (login Administrator).

## 1. Siapkan data demo (opsional, bisa dilepas)
```
docker compose exec backend bench --site donasi.localhost execute donasionline.setup.demo.pasang
docker compose exec backend bench --site donasi.localhost execute donasionline.setup.demo.lepas   # hapus data demo
```
Yang dibuat: Mitra "Nazhir Demo (contoh)" dengan nomor BWI contoh `DEMO-0001` (BUKAN nomor nyata), kampanye "Wakaf Sumur Desa (DEMO)" mode Titipan, 6 donasi Paid (5 berisi doa), dan satu penerusan ke nazhir (40% saldo). Penanda: slug `demo-`, `utm_source=demo-seed`; `lepas` hanya menghapus itu. Setelah `pasang`, halaman Wakaf berstatus "Dibuka" dan halaman Doa terisi.

## 2. Alur yang bisa ditunjukkan
| Alur | Langkah |
|---|---|
| Masuk OTP | Masuk > nomor HP > kode dikirim ke WhatsApp (kanal WA). Bila kanal WA mati: `bench --site donasi.localhost set-config donasionline_otp_dev_echo 1` lalu restart backend dan frontend; kode tampil di kotak biru kiri bawah |
| Donasi | Pilih kampanye > nominal > metode > bayar. Midtrans sandbox: selesaikan di simulator sandbox. Anti-bot (Turnstile) muncul hanya bila diminta Cloudflare |
| Bayar instan tanpa Midtrans | `tools/terapkan_midtrans.sh --matikan` (mode simulator), lalu petugas menandai lunas lewat `payment.simulate_paid` (Desk/konsol). Kembalikan dengan `tools/terapkan_midtrans.sh` sesuai panduan di `docs/PANDUAN-MIDTRANS.md` |
| Wakaf titipan | `/wakaf` menampilkan status penerusan ke nazhir (diterima, diteruskan, sisa). Di Desk: Penerusan Wakaf (draft oleh Petugas, submit oleh Akuntan) dan laporan "Saldo Titipan Wakaf" |
| Doa dan moderasi | `/doa` (nama disamarkan). Desk > laporan "Moderasi Doa" > Sembunyikan/Tampilkan. Doa berisi nomor telepon, tautan, email, atau kata terlarang tersembunyi otomatis sejak dibuat dan muncul di laporan ini |
| Donasi belum dijurnal | Desk > laporan "Donasi Belum Dijurnal" (wakaf, fidyah, qurban, atau posting mati) |

## 3. Yang perlu diketahui sebelum menampilkan
- Konten contoh milik organisasi lain (cerita, gambar bermerek "sedekah.id", mitra) masih tampil sampai pembersihan dijalankan (`docs/KONTEN-CONTOH.md`). Gambar dimuat dari server situs asal (hotlink): butuh internet.
- Jangan tampilkan docs/lpm atau berkas .env.
- Anti-bot: widget Turnstile hanya bekerja pada host yang didaftarkan di dashboard Cloudflare (localhost untuk uji lokal). Bila donasi/OTP dari UI gagal dengan "Verifikasi keamanan", matikan sementara: `bench --site donasi.localhost set-config turnstile_secret_key ""` lalu restart backend.
