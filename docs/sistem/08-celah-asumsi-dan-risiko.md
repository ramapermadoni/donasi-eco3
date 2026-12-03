# 08. Celah, Asumsi, dan Risiko (jujur)

Disegarkan 2026-11-30 (diperbarui setelah Sprint 1–5, 7 sebagian) terhadap kode HEAD. Katalog API: 09. Tanda: **TERBUKTI** (dijalankan), **KODE** (ada, belum dibuktikan nyata), **BELUM**.

## Yang berubah sejak versi 2026-11-22
- UI **sudah tersambung** ke backend (`apiShim.js`, mode gabung dan pisah); tidak lagi mode demo.
- Midtrans sandbox (Core/Snap) sudah ada di `gateway.py`; simulator tetap bawaan bila `midtrans_enabled` mati.
- Penghapusan akun, avatar, wakaf dua mode, penerusan wakaf, konten contoh, moderasi doa sudah dibangun.

## Belum dibangun / belum terbukti
1. **Pembayaran nyata**: VA sandbox lunas lewat simulator Midtrans (TERBUKTI sebelumnya, via polling). Pembuatan tagihan QRIS dan GoPay (Snap) di sandbox TERBUKTI menghasilkan QR dan tautan (2026-11-30); pelunasan QRIS lewat simulator dan popup Snap di browser BELUM; webhook dari Midtrans belum pernah sampai (URL terowongan gagal) sehingga jalur webhook teruji lokal saja (8 tes status: failed, expired, tak cocok, tak dikenal, tidak mundur). Pembayaran terlambat setelah Expired ditolak (butuh penanganan manual).
2. **OTP dan pengingat**: kanal WhatsApp (waspace) terpasang; pesan uji dan OTP TERBUKTI sampai ke ponsel pemilik; `donasionline_otp_dev_echo` = 0 di `donasi.localhost`; 6 tes pengiriman (header, badan, galat generik, kode/kunci tak bocor). Daftar dan masuk lewat UI dengan OTP WA TERBUKTI oleh pemilik (2026-12-03). Belum: pengingat Rutin ke nomor nyata, kanal email.
3. **UI belum diperiksa saya di browser**: warna, kartu status wakaf, halaman Doa, tombol di Desk belum dilihat langsung.
4. **Login lintas situs (mode pisah)**: cookie lintas situs belum diuji.
5. **Aturan akuntansi F1–F29**: sebagian besar belum dijawab pemilik. Dipilih: F1 platform = amil berizin, F7 kas/bank, F25 ditahan, F4 wakaf dua mode. `posting_enabled=0`; semua aturan jurnal PROVISIONAL.
6. **Wakaf, fidyah, qurban**: donasi tercatat penuh, tetapi jurnal diblokir (`BLOCKED_FUND_TYPES`); terlihat di laporan Donasi Belum Dijurnal. Aturan jurnalnya (F13, F23, dan akuntansi wakaf titipan) belum diputuskan.
7. **Penerusan Wakaf**: nilai bruto, tanpa biaya (F25) dan tanpa jurnal.
8. **Konten contoh**: sudah dibersihkan di `donasi.localhost` (2026-12-03, ada cadangan). UI kini membaca konten dari server; Beranda sepi sampai konten sendiri diisi. Berkas contoh di `ui/src/data` masih ikut build (hanya dipakai mode demo `VITE_REAL_API=0`). Halaman yang masih statis: gamifikasi, daftar misi Jalan Kebaikan, Qurban, teks kampanye berbahasa Inggris.
9. **Moderasi doa**: penyaringan otomatis ada (nomor telepon, tautan, email, kata terlarang; doa tersembunyi sejak dibuat, muncul di laporan Moderasi Doa), tetapi daftar kata sederhana dan dapat melewatkan variasi. Donor tidak diberi tahu bila doanya disembunyikan (keputusan pemilik: diam-diam).
10. **Qurban**: ditunda; jenis dana `qurban` diblokir di jurnal.
11. **Refund, nonhalal**: ditunda (lihat 07).
12. **Anti-bot**: Cloudflare Turnstile terpasang untuk tamu di donation.create, auth.request_otp, auth.register_donor, survey.submit (7 tes dengan Cloudflare di-mock). Widget lolos di browser pemilik pada localhost saat pendaftaran (2026-12-03); domain produksi belum. Amin tidak ditantang (dibatasi laju dan maks 10).
13. **Rate limit**: berbasis IP; nginx stack tidak memercayai XFF dari klien (diuji). Di belakang proxy produksi semua klien tampak satu IP sampai penerusan IP asli diatur (06, DEPLOY).
14. **Sanitasi HTML**: diuji (5 tes: kampanye id/en, artikel, penyaluran, legal, bundle en).
15. **Kalkulator zakat sisi server**: tidak ada (hanya harga emas; konstanta zakat di UI).
16. **Method tanpa rute UI** (sengaja): `content.video_list`, `banners`, `quran_jar`, `mitra_list`, `mitra_detail`, `payment.instructions` (09 bag. 1.3).
17. **Dokumen**: 01–04, 06–09 disegarkan; 04 punya bagian tambahan tulisan tangan (generator belum memuat Penerusan Wakaf). 09 diperiksa `tools/cek_katalog_api.py` (manual, belum di CI).

## ASUMSI (harus dikonfirmasi pemilik)
- Rumus poin gamifikasi = total donasi Paid / `idr_per_point` (default 1); klaim hadiah mati bawaan.
- Label skala survei (5 butir) dan 3 judul survei.
- Sponsor pool dipasangkan ke misi menurut urutan snapshot; nama sponsor "Hamba Allah".
- OTP: 6 digit, 5 menit, 5 percobaan. Batas amin 10 per pelaku per doa (dari komentar UI).
- Kedaluwarsa donasi 24 jam.
- Mode wakaf kosong/tak dikenal diperlakukan sebagai Titipan.
- Halaman Legal: merek diganti "donasi"; isi hukum **wajib ditinjau pemilik/penasihat hukum** karena asalnya organisasi lain. Klaim kelembagaan (DT Peduli, LAZNAS) sudah dibersihkan dari teks UI, tetapi konten contoh server belum.

## Risiko yang masih berlaku
- **Kepatuhan**: operasi sebagai penerima ZIS dan perantara wakaf bergantung pada izin (amil/LAZ) dan nazhir terdaftar BWI; sistem hanya menjaga gerbangnya, bukan memastikan izin itu ada. Lihat `docs/LEGAL-TINJAUAN.md`.
- Hotlink aset (±400 URL) bisa rusak bila sumber berubah; `v-html` dari konten dipakai di UI (disanitasi di keluaran API).
- Endpoint tulis tamu tanpa anti-bot (donasi, OTP, amin, survei).
- Tulisan API memakai `ignore_permissions=True`: kesalahan validasi di satu method langsung menjadi celah data.
- SPA tanpa SSR/meta (berbagi tautan di media sosial tanpa pratinjau).
- **Kredensial**: token GitHub milik pengguna pernah dibagikan di percakapan dan harus dicabut/diganti; Server Key sandbox Midtrans perlu dibuat ulang dan URL notifikasi dikosongkan.

## Pemeriksaan cakupan
`tools/cek_cakupan.py` memeriksa handover lama (44 endpoint, 29 Doctype) dan tidak mencakup endpoint baru. Untuk cakupan terkini pakai 09 dan 60 tes di `tests/`.
