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
| Avatar | preset hanya 32 berkas `/avatars/profesi/*.webp` (daftar tertutup, bukan pola); unggahan maks 2 MB, jenis dicek dari byte awal (bukan ekstensi/Content-Type), berkas publik bernama acak | TERUJI |
| Privasi doa | API publik selalu memasok doa dari server; nama donor disamarkan di server (`mask_name`); donasi anonim tidak membuka nama; amin maks 10 per pelaku | TERUJI |
| Moderasi doa | `doa.sembunyikan/tampilkan` hanya Petugas Donasi/System Manager; alasan wajib; tercatat (oleh, pada); doa tersembunyi hilang dari semua API publik | TERUJI. Belum ada penyaringan otomatis (nomor telepon, tautan) dan donor tidak diberi tahu |
| Gerbang wakaf (F4) | donasi wakaf ditolak di `donation.create` bila tidak ada nazhir (Titipan: Mitra bernomor BWI; Dikelola: lembaga terdaftar + nomor) | TERUJI |
| Pemisahan tugas Penerusan Wakaf | Petugas membuat draft; hanya Akuntan Donasi/System Manager submit/cancel; submit wajib referensi transfer; saldo titipan dihitung dari donasi Paid dikurangi penerusan ter-submit | TERUJI |
| Konten contoh | pembersihan `konten_contoh.bersihkan` default dry-run; kampanye inti (`sedekah`, `zakat-*`, `wakaf-umum`, `fidyah`) tak pernah dihapus; kampanye berdonasi/berjadwal dinonaktifkan, tidak dihapus | TERUJI |
| Penulisan API | method tamu menulis dengan `ignore_permissions=True`; validasi dan pemeriksaan kepemilikan di dalam method adalah satu-satunya penjaga | KODE; tinjau tiap method baru |
| Anti-bot | Cloudflare Turnstile untuk tamu pada donation.create, auth.request_otp, auth.register_donor, survey.submit; aktif bila `turnstile_secret_key` ada di site_config; amin tidak ditantang (dibatasi laju dan maks 10). Verifikasi tertutup bila Cloudflare tak terjangkau | TERUJI (mock Cloudflare). Widget di UI belum teruji di browser dengan domain yang didaftarkan |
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
| Notifikasi Donor (sudah dibaca) | 90 hari sejak dibaca; yang belum dibaca tidak dihapus | `notifikasi.bersihkan_lama` (scheduler harian) — KODE, TERUJI |
| Permintaan OTP | 90 hari | idem — KODE |
| Log atribusi | 90 hari | belum ada log atribusi terpisah (atribusi disimpan di Donation, mengikuti retensi donasi) |
| Donation, Journal Entry | permanen (catatan keuangan) | — |
| Doa Amin | mengikuti Donation; nama pelaku dikosongkan saat akun dihapus | — |
| Penerusan Wakaf | permanen (catatan keuangan) | — |
| Alasan moderasi doa | mengikuti Donation | — |

## Audit penulisan oleh tamu dan `ignore_permissions` (Sprint 5.4, 2026-11-30)
Dasar: kode `api/*.py` yang dibaca pada sesi ini dan tes di `tests/`. Method yang menulis lewat `ignore_permissions=True` hanya aman karena validasi di dalam method; tabel ini mencatat penjaganya.

| Method (tamu) | Menulis | Penjaga | Tes |
|---|---|---|---|
| donation.create | Donation | batas laju 20/mnt, Turnstile (tamu), nominal/mata uang/kampanye/gerbang wakaf, panjang UTM, filter doa otomatis | test_donasi_validasi_dan_atribusi, test_captcha, test_doa_filter |
| payment.create | Permintaan Pembayaran | batas laju 20/mnt; butuh id donasi acak (tak tertebak); donasi harus Pending; metode aktif dan dalam batas; idempoten | test_donasi_pembayaran_webhook_paid |
| payment.webhook | Permintaan Pembayaran, Donation | tanda tangan SHA-512 wajib, jumlah cocok, status hanya maju | test_pembayaran_status |
| auth.request_otp | Permintaan OTP | batas laju 5/10 mnt, Turnstile | test_captcha, test_notify |
| auth.verify_otp | Permintaan OTP, Donor (login) | batas laju 10/10 mnt, 5 percobaan, kode hash | test_otp_salah_dan_percobaan_dibatasi |
| auth.register_donor | Donor, User, lalu mengirim OTP | batas laju 5/10 mnt, Turnstile (tamu). Catatan: pendaftaran tidak membuktikan kepemilikan nomor (siapa pun bisa mendaftarkan nomor orang lain); masuk tetap mensyaratkan OTP ke nomor itu | test_auth_alur_register_otp_login_me_logout, test_captcha |
| doa.amin | Doa Amin | batas laju 60/mnt, maks 10 per pelaku, doa harus Paid dan tidak tersembunyi. TANPA Turnstile (per ketukan, akan mengganggu) | test_doa_amin_notifikasi |
| survey.submit | Jawaban Survei | batas laju 10/mnt, Turnstile, rating dalam skala | test_survei, test_captcha |

Method pengguna login memakai `current_donor()` atau pemeriksa kepemilikan (`_mine`, `_own`) sehingga hanya menyentuh data milik sendiri: recurring.*, baik.*, gamification.claim_reward, donor.update_profile, auth.set_avatar/delete_account, notification.mark_read. Method petugas (`doa.sembunyikan/tampilkan`, `payment.simulate_paid`) memakai `frappe.only_for`.

**Keluaran XSS:** deskripsi kampanye (id/en), artikel, penyaluran, dan halaman legal melewati `clean_html`; diuji dengan payload `<script>`, `onerror`, `javascript:`, `<iframe>`, `onload` (tests/test_keamanan.py, 4 tes). Teks doa dan nama donor ditampilkan sebagai teks (bukan `v-html`).

**IP klien dan batas laju (5.5):** nginx dalam stack menimpa `X-Forwarded-For` dengan alamat peer langsung, sehingga klien tidak bisa menyamar IP untuk menghindari batas (diuji: 12 permintaan dengan XFF berbeda tetap terkena 429 di permintaan ke-11). Konsekuensi untuk produksi: bila ada proxy/CDN di depan nginx, **semua klien tampak satu IP** dan saling membatasi. Atur `set_real_ip_from <alamat proxy tepercaya>` dan `real_ip_header X-Forwarded-For` (variabel `UPSTREAM_REAL_IP_ADDRESS` / `UPSTREAM_REAL_IP_HEADER` di image Frappe) pada nginx; jangan percaya header itu dari sumber lain. Di dev, semua permintaan dari host terlihat sebagai IP gerbang Docker.

**Pemindai rahasia (5.6):** `tools/pindai_rahasia.sh` memindai baris yang ditambahkan; hook `.githooks/pre-push` menjalankannya. Aktifkan per salinan repo: `git config core.hooksPath .githooks`. Pola: token GitHub, kunci server Midtrans, kunci WA, Site/Secret Key Turnstile, kunci privat PEM.
