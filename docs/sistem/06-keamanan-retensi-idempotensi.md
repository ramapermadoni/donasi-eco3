# 06. Keamanan, Retensi, Idempotensi

Disegarkan 2026-11-30 terhadap kode HEAD (60 tes di `uji.localhost`). Katalog endpoint ada di 09.

Kolom Status: **TERUJI** (ada tes yang lulus), **KODE** (ada di kode, belum diuji otomatis), **BELUM**.

## Keamanan
| Kontrol | Penerapan | Status |
|---|---|---|
| Tulis publik dibatasi laju | `@rate_limit` pada create donasi (20/mnt), payment.create (20/mnt), request_otp (5/10 mnt), verify_otp (10/10 mnt), register (5/10 mnt), amin (60/mnt), survei (10/mnt), klaim hadiah (10/mnt), start misi (30/mnt) | request_otp diuji lewat HTTP: panggilan ke-6 = 429. Lainnya KODE. **Catatan:** kunci laju berbasis IP; di belakang proxy semua klien bisa tampak satu IP bila header IP asli tak diteruskan (cek konfigurasi nginx saat produksi) |
| Validasi masukan | nominal minimal Rp3.000, mata uang IDR saja, telepon 9-15 digit, panjang UTM 100, nama/pesan dipotong, metode dan kampanye harus ada | TERUJI |
| Id donasi tak tertebak | id publik = `gateway_order_id` acak 20 karakter; nama internal `DON-xxxxx` tidak pernah dikembalikan API | TERUJI |
| OTP | kode 6 digit acak, disimpan sebagai hash bergaram, kedaluwarsa 5 menit, maks 5 percobaan, tidak dikembalikan ke klien kecuali konfigurasi uji `donasionline_otp_dev_echo` | TERUJI |
| Webhook | tanda tangan SHA-512 (`order_id+status_code+gross_amount+server_key`); tanpa `midtrans_server_key` semua ditolak; jumlah harus cocok; hanya maju | TERUJI untuk logika. Rumus SHA-512 ada di `gateway.signature`. Notifikasi nyata dari Midtrans ke webhook **belum terbukti sampai** (tes URL notifikasi gagal karena terowongan publik); pelunasan sandbox kini bertumpu pada polling status (`donation.status` memanggil `gateway.fetch_status`, maks 1x/10 detik/donasi). Order tak dikenal dengan tanda tangan sah dijawab 200 dan diabaikan |
| Rahasia | Server Key hanya di site_config (bukan di kode/log/galat/klien); `snap_config` hanya clientKey; pemindaian pola token GitHub dan kunci server Midtrans sebelum tiap push; `.env` dan `docs/lpm/` tidak masuk git | TERUJI (bentuk respons); pemindaian = prosedur manual, belum otomatis di CI |
| Izin | method baca publik `allow_guest`; method pribadi memerlukan login dan memeriksa kepemilikan (jadwal, sesi, klaim); `simulate_paid` hanya System Manager/Petugas Donasi | TERUJI |
| HTML dari konten | disanitasi dengan `clean_html` Frappe pada keluaran (deskripsi kampanye, penyaluran, artikel, legal) | KODE; belum ada tes dengan payload `<script>` |
| Penghapusan akun | anonimkan Donor, putus tautan donasi, **kosongkan pesan doa** (`Donation.message`) dan nama pelaku di Doa Amin, batalkan Jadwal Rutin, hapus berkas avatar, nonaktifkan User; catatan keuangan tetap (kewajiban pembukuan) | TERUJI. Kebijakan hukum retensi data keuangan perlu dikonfirmasi |
| Avatar | preset hanya `/avatars/a01..a17.webp` (regex); unggahan maks 2 MB, jenis dicek dari byte awal (bukan ekstensi/Content-Type), berkas publik bernama acak | TERUJI |
| Privasi doa | API publik selalu memasok doa dari server; nama donor disamarkan di server (`mask_name`); donasi anonim tidak membuka nama; amin maks 10 per pelaku | TERUJI |
| Moderasi doa | `doa.sembunyikan/tampilkan` hanya Petugas Donasi/System Manager; alasan wajib; tercatat (oleh, pada); doa tersembunyi hilang dari semua API publik | TERUJI. Belum ada penyaringan otomatis (nomor telepon, tautan) dan donor tidak diberi tahu |
| Gerbang wakaf (F4) | donasi wakaf ditolak di `donation.create` bila tidak ada nazhir (Titipan: Mitra bernomor BWI; Dikelola: lembaga terdaftar + nomor) | TERUJI |
| Pemisahan tugas Penerusan Wakaf | Petugas membuat draft; hanya Akuntan Donasi/System Manager submit/cancel; submit wajib referensi transfer; saldo titipan dihitung dari donasi Paid dikurangi penerusan ter-submit | TERUJI |
| Konten contoh | pembersihan `konten_contoh.bersihkan` default dry-run; kampanye inti (`sedekah`, `zakat-*`, `wakaf-umum`, `fidyah`) tak pernah dihapus; kampanye berdonasi/berjadwal dinonaktifkan, tidak dihapus | TERUJI |
| Penulisan API | method tamu menulis dengan `ignore_permissions=True`; validasi dan pemeriksaan kepemilikan di dalam method adalah satu-satunya penjaga | KODE; tinjau tiap method baru |
| Anti-bot | belum ada CAPTCHA pada endpoint tulis tamu (donasi, OTP, amin, survei) | BELUM |
| Pengiriman OTP/pengingat | kanal WA/email diatur lewat Pengaturan; OTP dev-echo harus dimatikan di produksi (`donasionline_otp_dev_echo`) | BELUM terbukti dengan kanal nyata |

## Idempotensi
| Operasi | Kunci | Status |
|---|---|---|
| Jurnal E2/E3/E4/E5 | `donation_ref` unik pada Journal Entry (`{DON}:RECEIPT`, `:AMIL`, `:FEE`, `{STL}:SETTLE`) | TERUJI (W4) |
| Webhook berulang | status Permintaan Pembayaran `paid` final | TERUJI |
| payment.create berulang | donasi+metode+pending -> permintaan yang sama | TERUJI |
| Eksekusi Rutin | satu baris per (jadwal, tanggal) | TERUJI |
| Impor snapshot | lewati yang sudah ada; item contoh ditandai `is_sample`; bila konten contoh sudah dibersihkan, item contoh tidak dibuat ulang | TERUJI |
| Penerusan Wakaf | submit sekali; saldo dihitung ulang dari data, bukan counter | TERUJI |
| Moderasi doa | sembunyikan/tampilkan berulang tidak mengubah hasil akhir | TERUJI |
| Seed keuangan | cek keberadaan | TERUJI (W3) |

## Retensi (USULAN dari W0; belum dikonfirmasi pengguna)
| Data | Retensi | Mekanisme |
|---|---|---|
| Log Pengingat Rutin | 24 bulan | `recurring.purge_logs` (scheduler harian) — KODE |
| Permintaan OTP | 90 hari | idem — KODE |
| Log atribusi | 90 hari | belum ada log atribusi terpisah (atribusi disimpan di Donation, mengikuti retensi donasi) |
| Donation, Journal Entry | permanen (catatan keuangan) | — |
| Doa Amin | mengikuti Donation; nama pelaku dikosongkan saat akun dihapus | — |
| Penerusan Wakaf | permanen (catatan keuangan) | — |
| Alasan moderasi doa | mengikuti Donation | — |
