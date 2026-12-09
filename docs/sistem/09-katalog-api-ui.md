# 09. Katalog API untuk UI (backend = app Frappe `donasionline`)

Sumber: `ui/src/apiShim.js` (route yang dipanggil UI) dicocokkan dengan `@frappe.whitelist` di `apps/donasionline/donasionline/api/*.py`.
Pemeriksa otomatis: `python3 tools/cek_katalog_api.py` (setiap method whitelisted harus tercatat di sini; setiap rute shim harus menunjuk method yang ada).
Dokumen 05 dibuat dari katalog `sedekah.id` lama dan tidak lagi mencerminkan kode; dokumen ini yang berlaku.
Catatan: kolom DocType dibaca dari kode (FAKTA); ringkasan perilaku yang bukan dari baris kode ditandai ASUMSI.

## 0. Arsitektur

```
UI (Vue)  --fetch /api/...-->  apiShim.js  --/api/method/donasionline.api.<modul>.<fungsi>-->  Frappe (app donasionline) --> DocType (MariaDB)
                                                                                            \--> ERPNext (Journal Entry, bila posting aktif)
Midtrans --POST /api/method/donasionline.api.payment.webhook--> Frappe
```

- App `donasionline` = backend tunggal. Docker hanya lingkungan dev/uji; produksi cukup bench Frappe + ERPNext + app ini.
- Respons Frappe `{message: X}` dibuka shim menjadi `X`; galat menjadi `{error: "..."}`.
- Mode gabung: UI dilayani Frappe (`UiRenderer`, build `npm run build:gabung`), satu domain. Mode pisah: `VITE_API_BASE` + cookie lintas situs.
- Tamu yang menulis (donation.create, auth.request_otp, auth.register_donor, survey.submit) wajib menyertakan `cf_token` (Cloudflare Turnstile) bila `turnstile_secret_key` diatur di site_config; pengguna login tidak ditantang. Shim mengurus ini otomatis.
- Tulis (POST) memakai header `X-Frappe-CSRF-Token` dari `auth.me` / `verify_otp`.
- Tamu = `allow_guest=True`. "Login" = sesi Frappe milik User yang tertaut ke Donor. "Petugas" = peran Petugas Donasi / System Manager.

## 1. Daftar endpoint

Batas laju: donation.create 20/mnt, payment.create 20/mnt, doa.amin 60/mnt, baik.start 30/mnt, gamification.claim_reward 10/mnt, survey.submit 10/mnt, auth.request_otp 5/10 mnt, auth.verify_otp 10/10 mnt, auth.register_donor 5/10 mnt.

### 1.1 Autentikasi dan akun (`auth.py`)
| Route UI | Method | Akses | Parameter | DocType | Catatan |
|---|---|---|---|---|---|
| GET /api/auth/me | auth.me | tamu | - | Donor | `{user, csrf_token}`; user null bila belum masuk |
| POST /api/auth/otp/request | auth.request_otp | tamu | phone, cf_token | Permintaan OTP (tulis) | kirim via notify (WA/email); `dev_code` hanya bila `donasionline_otp_dev_echo` |
| POST /api/auth/otp/verify | auth.verify_otp | tamu | phone, code | Permintaan OTP, Donor | benar + donor ada → login; donor belum ada → `needs_register` |
| POST /api/auth/register | auth.register_donor | tamu | name, phone, email, birthdate, city, job, goal, source, cf_token | Donor, User (tulis) | membuat User Website + Donor |
| POST /api/auth/logout | auth.logout | login | - | - | |
| POST /api/auth/delete-account | auth.delete_account | login | confirm="HAPUS" | Donor, Donation, Doa Amin, Jadwal Rutin, User | anonimkan, kosongkan pesan doa, batalkan jadwal, hapus avatar |
| POST /api/donor/avatar | auth.set_avatar | login | preset atau berkas (FormData) | File, Donor | preset `/avatars/profesi/*.webp` (32 gambar, daftar tertutup); unggahan maks 2 MB, dicek magic byte |
| GET /api/auth/google/status | auth.google_status | tamu | - | - | selalu `enabled=false` |

### 1.2 Donor (`donor.py`, `gamification.py`, `notification.py`)
| Route UI | Method | Akses | DocType | Catatan |
|---|---|---|---|---|
| GET /api/donor/stats | donor.stats | login | Donation (agregat) | |
| GET /api/donor/donations | donor.donations | login | Donation | riwayat donasi donor |
| GET /api/donor/doa | donor.my_doa | login | Donation, Doa Amin | doa milik donor + jumlah amin |
| PUT/PATCH /api/donor/profile | donor.update_profile | login | Donor (ubah) | field: full_name, email |
| GET /api/donor/gamification | gamification.get | login | Hadiah Gamifikasi, Pengaturan Gamifikasi, Donor | poin dihitung dari donasi Paid (rumus = ASUMSI) |
| POST /api/donor/gamification/claim | gamification.claim_reward | login | Klaim Hadiah (tulis), Donor.points_spent | wajib `claim_enabled`; kunci baris Donor agar poin tidak ganda |
| GET /api/brand | content.brand | tamu | Website Settings, Navbar Settings, Company, Pengaturan Donasi | Logo/favicon/nama mengikuti Frappe. Logo: Website Settings.app_logo → Navbar Settings.app_logo → Company.company_logo; favicon: Website Settings.favicon → logo; nama: Company.company_name → Pengaturan Donasi.org_name → "Donasi". `custom`=false → UI memakai logo kata bawaan. UI: `brandStore.js`, `BrandLogo.vue` (header, halaman Akun), favicon tab, overlay video |
| GET /api/notifications | notification.list_notifications | tamu* | Notifikasi Donor | *tamu → daftar kosong. Query: `kategori` (transaksi/kabar/doa/info), `start`, `limit` (maks 50). Hasil: `unread`, `per_kategori`, `items[]`, `has_more` |
| POST /api/notifications | notification.mark_read | login | Notifikasi Donor.read_at (+ Doa Amin.read_at) | body `{id}` satu, `{kategori}` satu kategori, kosong = semua; hanya milik donor sendiri |

**Notifikasi donor** (`notifikasi.py`, DocType `Notifikasi Donor`, UI: lonceng `NotifBell.vue` + halaman `/notifikasi`). Dibuat saat kejadian, idempoten lewat `dedup_key` unik; kegagalan membuatnya tidak pernah menggagalkan pembayaran (`notifikasi.aman`). Hanya donor berakun (donasi tamu tak punya penerima).
| Kategori | Pemicu | dedup_key |
|---|---|---|
| transaksi | donasi dibuat (belum bayar, tombol *Lanjutkan pembayaran*), lunas, gagal, kedaluwarsa; status akhir menghapus notifikasi *menunggu* | `trx:<donasi>:<status>` |
| doa | amin atas doa milik donor; SATU notifikasi per doa, isinya diperbarui dan jadi belum-dibaca lagi | `doa:<donasi>` |
| kabar | **Target program**: setelah donasi lunas, bila program (bukan sistem/contoh, bertarget) melewati 90% atau 100%, donatur program itu diberi tahu sekali per ambang (ambang tertinggi saja) | `target90:` / `target100:` + `<kampanye>:<donor>` |
| transaksi (pengingat) | job per jam `notifikasi.donasi_tertunda`: donasi Pending milik donor yang tinggal ≤3 jam diberi pengingat *Segera selesaikan pembayaran*; yang sudah lewat batas ditandai Expired + notifikasi | `trx:<donasi>:ingat` |
| info | DocType **Pengumuman Donor** (Desk): tombol *Kirim ke semua donor* (konfirmasi, hanya sekali, hanya System Manager/Petugas Donasi) | `info:<pengumuman>:<donor>` |
| kabar | Artikel baru (semua donor), Kampanye baru/aktif (semua donor; hanya yang dibuat <3 hari, bukan contoh/sistem), Penyaluran baru (donor kampanye terkait, atau semua bila tak terkait), Laporan Donasi baru (semua). Disebar lewat job latar `short`, per 500 donor commit | `artikel:`, `kampanye:`, `penyaluran:`, `laporan:` + `:<donor>` |


### 1.3 Kampanye dan konten publik (`campaign.py`, `content.py`, `zakat.py`)
| Route UI | Method | DocType | Catatan |
|---|---|---|---|
| GET /api/campaigns/feed | campaign.list_campaigns | Kampanye Donasi | limit, offset, category |
| GET /api/campaigns/:slug | campaign.detail | Kampanye Donasi, Mitra | terkumpul dan persen dihitung dari donasi Paid |
| GET /api/campaigns/:slug/donors | campaign.donors | Donation | hanya Paid; anonim jadi Hamba Allah; pesan yang disembunyikan moderasi tidak ikut |
| GET /api/teman | campaign.teman | Donation | halaman Teman: donasi Paid terbaru semua kampanye, nama disamarkan, tanpa pesan |
| GET /api/campaigns/:slug/updates | campaign.updates | Penyaluran | kabar kampanye |
| GET /api/campaigns/:slug/wakaf | campaign.wakaf_status | Kampanye Donasi, Mitra, Penerusan Wakaf, Pengaturan Donasi | status dibuka/belum + penerusan ke nazhir (publik) |
| GET /api/penyaluran, /meta, /:slug | content.penyaluran_list / penyaluran_meta / penyaluran_detail | Penyaluran | |
| GET /api/laporan | content.laporan_list | Laporan Donasi | |
| GET /api/artikel, /:slug | content.artikel_list / artikel_detail | Artikel | |
| GET /api/video/latest | content.video_latest | Video Donasi | |
| GET /api/fitur | content.fitur | Pengaturan Fitur | saklar fitur untuk UI (quranJar, sedekahRutin, jejakKebaikan, jalanKebaikan, internasional, **qurban**, **videoMini, ajakanDaftar, popupAamiin** (elemen beranda: bawaan HIDUP, bisa dimatikan satu per satu); **biayaPilihan** (1 bila penyedia Pivot + biaya "Donor memilih": form donasi menampilkan kotak "bantu tanggung biaya"); semua bawaan mati); saklar Turnstile bekerja di server. `qurban` mati: rute /qurban dialihkan ke /campaigns, kategori Qurban di Program dan menu popup yang menautkan /qurban disembunyikan dan tampak lewat `captcha.config` |
| GET /api/video/state | video.state | Video Donasi, Reaksi Video, Komentar Video | hitungan (angka dasar + aksi nyata) dan status suka/simpan pengguna |
| POST /api/video/toggle | video.toggle | Reaksi Video | `jenis` suka/simpan; wajib masuk; 60/menit |
| GET /api/video/:id/comments | video.comments | Komentar Video | komentar yang disembunyikan hanya terlihat penulisnya |
| POST /api/video/:id/comments | video.comment_add | Komentar Video | wajib masuk; maks 300 karakter; 10/menit; disaring `doa_filter` (diam-diam) |
| POST /api/video/comments/:id/report | video.comment_report | Reaksi Video, Komentar Video | sekali per donor; 3 laporan menyembunyikan komentar |
| GET /api/home/popup-menu | content.popup_menu | Pengaturan Beranda | |
| GET /api/wilayah | content.wilayah | Wilayah | pencarian `q` |
| GET /api/legal | content.legal | Halaman Legal, Pengaturan Donasi | |
| GET /api/content/bundle | content.bundle | Pengaturan Donasi + konten | hanya berisi bila `konten_contoh_dibersihkan`; UI lalu menimpa konten statis |
| GET /api/gold-price | zakat.gold_price | Harga Emas | cadangan 2.300.000 |
Tersedia di backend tetapi belum dirutekan shim (sengaja dibiarkan; bundle konten dan berkas statis sudah memenuhi kebutuhan UI): `content.video_list`, `content.banners`, `content.quran_jar`, `content.mitra_list`, `content.mitra_detail`, `payment.instructions`.

### 1.3b Anti-bot dan misi
| Route UI | Method | Akses | Catatan |
|---|---|---|---|
| GET (langsung, bukan lewat route lama) | captcha.config | tamu | `{enabled, siteKey}`; hanya site key, secret tidak pernah keluar |
| GET /api/baik/missions | baik.missions | tamu | misi + sisa voucher; UI memuatnya saat start dan menimpa data statis |

### 1.4 Donasi dan pembayaran (`donation.py`, `payment.py`)
| Route UI | Method | Akses | DocType | Catatan |
|---|---|---|---|---|
| POST /api/donations | donation.create | tamu (+cf_token) | Donation (tulis), Kampanye Donasi, Mitra, Donor | doa mencurigakan (nomor telepon, tautan, email, kata terlarang) tersembunyi otomatis via `doa_filter`, donasi tetap tercatat; min Rp3.000, IDR saja; id publik acak (`gateway_order_id`); wakaf ditolak bila gerbang F4 tertutup; kedaluwarsa 24 jam |
| GET /api/payment/methods | payment.methods | tamu | Metode Pembayaran | |
| GET /api/payment/snap-config | payment.snap_config | tamu | - | hanya client key |
| POST /api/payment/create | payment.create | tamu | Permintaan Pembayaran (tulis), Donation.payment_method | idempoten per (donasi, metode); memanggil gateway (simulator atau Midtrans) |
| GET /api/donasi/:id | donation.status | tamu | Donation, Permintaan Pembayaran | bila Midtrans pending, memeriksa status ke Midtrans (maks 1x/10 dtk); menandai Expired bila lewat batas |
| GET /api/donasi/:id/qr | payment.qr_png | tamu | Permintaan Pembayaran | PNG dari qr_string |
| (bukan UI) POST payment.webhook | payment.webhook | tamu + tanda tangan | Permintaan Pembayaran, Donation | tanda tangan SHA512 wajib; order tak dikenal dijawab 200 diabaikan; jumlah harus cocok |
| (bukan UI) POST payment.webhook_xendit | payment.webhook_xendit | tamu + header x-callback-token | Permintaan Pembayaran, Donation | token dashboard Xendit wajib (tanpa token terkonfigurasi = ditolak); status lunas dikonfirmasi ulang ke API Xendit; order tak dikenal dijawab 200 diabaikan |
| (bukan UI) POST payment.simulate_paid | payment.simulate_paid | Petugas | Permintaan Pembayaran | hanya pembayaran simulasi |

### 1.5 Doa
| Route UI | Method | Akses | DocType | Catatan |
|---|---|---|---|---|
| GET /api/doa | doa.list_doa | tamu | Donation | Paid, ada pesan, tidak disembunyikan (manual atau otomatis), nama disamarkan |
| GET /api/doa/untuk-diaminkan | doa.for_amin | tamu | Donation | |
| POST /api/doa/:id/amin | doa.amin | tamu | Doa Amin (tulis) | maks 10 per pelaku per doa |
| (bukan UI) doa.sembunyikan, doa.tampilkan | - | Petugas | Donation (doa_disembunyikan + alasan/oleh/pada) | dipakai lewat laporan Moderasi Doa di Desk |

### 1.6 Rutin, Jalan Kebaikan, survei
| Route UI | Method | Akses | DocType | Catatan |
|---|---|---|---|---|
| GET /api/recurring/schedules/me | recurring.me | login | Jadwal Rutin | |
| GET /api/recurring/streak | recurring.streak | login | Jadwal Rutin | |
| POST /api/recurring/schedules | recurring.create | login | Jadwal Rutin | |
| POST /api/recurring/schedules/save | recurring.save_schedule | login | Jadwal Rutin | satu jadwal aktif per donor |
| POST .../:id/execute, /execute/makeup | recurring.execute / execute_makeup | login | Jadwal Rutin, Donation | membuat Donation Pending via `donation.create`; idempoten per (jadwal, tanggal); jendela susulan GRACE_DAYS |
| POST .../:id/(pause\|resume\|cancel) | recurring.set_state | login | Jadwal Rutin | |
| PATCH .../:id | recurring.update | login | Jadwal Rutin | hanya is_anonymous |
| POST /api/baik/start, claim, release | baik.start / claim / release | login | Misi Kebaikan, Sesi Kebaikan, Pool Sponsor Kebaikan | reservasi voucher atomik; sesi kedaluwarsa mengembalikan saldo pool |
| GET/POST /api/satisfaction-survey | survey.get / survey.submit | tamu | Survei Kepuasan, Jawaban Survei | pertanyaan acak |
| (terjadwal) recurring.run_due (tiap jam), recurring.purge_logs (harian) | - | scheduler | Jadwal Rutin, Log Pengingat Rutin | |

## 2. Alur data utama

### 2.1 Donasi sampai lunas dan jurnal
```
1 POST donation.create        -> Donation(Pending, gateway_order_id acak, expired_at +24 jam)
2 POST payment.create         -> gateway.charge (simulator | Midtrans Core/Snap) -> Permintaan Pembayaran(pending) + data QR/VA/redirect
3a Midtrans POST webhook      -> verifikasi tanda tangan -> payment._apply_status
3b UI polling GET donation.status -> (Midtrans) fetch_status -> payment._apply_status   [cadangan webhook]
4 _apply_status(paid)         -> Permintaan Pembayaran=paid -> Donation.mark_paid():
                                  Donation Pending->Paid (paid_at)
                                  _after_paid: agregat Donor, agregat Mitra, recurring.on_donation_paid (streak)
                                  journals.post_receipt + post_amil  -> Journal Entry   [hanya bila posting_enabled=1]
5 gagal/kedaluwarsa           -> Donation=Failed|Expired
```
Aturan: status hanya maju; `paid` final; jumlah gateway harus sama dengan Donation.amount. Jurnal wakaf, fidyah, qurban diblokir (`journals.BLOCKED_FUND_TYPES`) tetapi donasinya tetap tercatat; terlihat di laporan Donasi Belum Dijurnal. Aturan akuntansi masih PROVISIONAL (`posting_enabled=0`).

### 2.2 Wakaf titipan sampai diteruskan ke nazhir
```
donation.create (fund_type=wakaf) -> gerbang _wakaf_dibuka(kampanye):
     mode Titipan  : kampanye terikat Mitra dengan nazhir_no_bwi
     mode Dikelola : Pengaturan Donasi.nazhir_terdaftar + nazhir_no_bwi
   tertutup -> ditolak
donasi Paid -> saldo titipan = sum(Donation Paid wakaf) - sum(Penerusan Wakaf submitted)
Petugas buat Penerusan Wakaf (draft) -> Akuntan/System Manager submit (wajib referensi_transfer)
GET campaign.wakaf_status -> UI WakafStatus menampilkan total terkumpul dan yang sudah diteruskan
Laporan: Saldo Titipan Wakaf. Nilai bruto; fee belum diputuskan (F25).
```

### 2.3 Doa dan amin
```
Donation.message (saat donasi) + Paid -> tampil di doa.list_doa (nama disamarkan di server)
doa.amin -> Doa Amin (maks 10 per pelaku) -> notification.list_notifications milik donor -> mark_read
Petugas: laporan Moderasi Doa -> doa.sembunyikan(alasan wajib) -> hilang dari API publik; tampilkan membalikkan
```

### 2.4 Login OTP
```
request_otp -> Permintaan OTP (hash kode, kedaluwarsa 5 mnt) -> notify.send_otp
verify_otp  -> maks 5 percobaan; benar -> login_as(User donor) + csrf_token; donor baru -> needs_register -> register_donor
```

### 2.5 Konten contoh ke konten sendiri
```
awal: UI memakai berkas statis (sedekah.js, mitra.json, videos.json)
konten_contoh.bersihkan -> menandai Pengaturan Donasi.konten_contoh_dibersihkan
content.bundle replace=true -> contentLoader menimpa data statis; halaman detail membaca server
```

## 3. DocType yang ditulis oleh API (ringkas)
Tamu (tanpa login) dapat menulis: Donation, Permintaan Pembayaran, Permintaan OTP, Doa Amin, Jawaban Survei, Donor+User (register). Pengguna login: Donor, File, Jadwal Rutin, Sesi Kebaikan, Klaim Hadiah. Petugas: Donation (moderasi doa), Penerusan Wakaf (di Desk). Semua tulisan dari API memakai `ignore_permissions=True` setelah validasi di kode, jadi validasi di method adalah satu-satunya penjaga; jangan buka method baru tanpa pemeriksaan kepemilikan.

## 4. Celah yang diketahui
1. Midtrans sandbox: pembuatan tagihan QRIS dan GoPay (Snap) terbukti menghasilkan QR dan tautan; pelunasan QRIS lewat simulator belum dibuktikan, popup Snap belum diuji di browser.
2. Pengiriman OTP dan pengingat lewat WA/email belum dibuktikan dengan kanal nyata.
3. Penerusan Wakaf bruto; fee (F25) dan jurnalnya belum ada.
4. Halaman gamifikasi, misi Jalan Kebaikan (daftar), Qurban, dan teks kampanye berbahasa Inggris masih statis.
5. Penyaringan doa otomatis hanya pola jelas (nomor, tautan, email, kata terlarang); donor tidak diberi tahu bila doanya disembunyikan (keputusan pemilik: diam-diam).
6. Method tanpa rute shim di bagian 1.3 sengaja belum dipakai UI.
7. Dokumen 01–04 dan 06–08 belum disegarkan terhadap perubahan sejak 2026-11-22.

**Penyelenggara di overlay video** (`brand.penyelenggara`): `video_list` menyertakan `organizer` {name, avatar, verified} dari program (organizer_name/organizer_avatar, atau Mitra). Kosong → UI memakai merek platform (nama + logo Company) dengan centang biru; centang untuk penyelenggara lain hanya bila Mitra `verified`.
