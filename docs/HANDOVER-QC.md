# Handover sesi QC (donasi-eco3)

Dibuat 2026-12-08, untuk sesi chat khusus **quality control**. Pembaca: sesi Claude Code berikutnya dan pemilik.
Tempelkan prompt di [PROMPT-SESI-QC.md](PROMPT-SESI-QC.md) sebagai pesan pertama.

Tujuan sesi QC: **membuktikan** apa yang sudah jalan, menemukan cacat, dan melaporkannya dengan bukti. Bukan membangun fitur baru.
Perbaikan cacat kecil boleh langsung dikerjakan (izin commit + push tetap berlaku); cacat besar atau yang butuh keputusan dilaporkan dulu.

## 1. Sistem singkat

- Frappe 16 + ERPNext di Docker, app kustom `donasionline` (`apps/donasionline/`), UI Vue di `ui/`.
- Dibangun menyatu: `cd ui && npm run build:gabung` menulis ke `apps/donasionline/donasionline/public/ui`.
- Web: Beranda donasi http://localhost:8082/donasi (sejak 2026-12-09; `/` milik Frappe). Hanya localhost. Desk petugas: http://localhost:8082/desk (Frappe 16, bukan `/app`).
- Site utama `donasi.localhost`, site uji otomatis `uji.localhost`. Repo: github.com/ramapermadoni/donasi-eco3 (cabang `main`).
- Merek "donasi", warna utama biru `#005399`. Bahasa kerja Indonesia.
- UI memanggil `/api/...` lama; `ui/src/apiShim.js` menerjemahkannya ke `/api/method/donasionline.api.*`. Katalog lengkap: [sistem/09-katalog-api-ui.md](sistem/09-katalog-api-ui.md) (74 method).

## 2. Keadaan saat serah terima

| Hal | Keadaan |
|---|---|
| Tes otomatis | 111 lulus (`uji.localhost`), 2026-12-09 |
| Konten contoh | sudah dibersihkan; Beranda sepi sampai kampanye asli dibuat (0 kampanye aktif) |
| Data di `donasi.localhost` | 29 donasi (3 Paid), 8 donor, 3 banner uji, 3 video uji, 1 komentar uji |
| Turnstile | **MATI** (bawaan, keputusan pemilik 2026-12-08). Nyalakan di Pengaturan Fitur sebelum situs dibuka untuk umum |
| Midtrans | sandbox; VA (BNI/BRI/Permata/BSI/CIMB/Mandiri) lewat Core API; polling, webhook belum |
| QRIS/GoPay | tidak aktif di akun sandbox ini (simulator menolak). Uji hanya di produksi |
| OTP | WhatsApp (waspace) aktif; `dev_echo` mati |
| Jurnal akuntansi | `posting_enabled = 1` di `donasi.localhost` sejak 2026-12-08 atas permintaan pemilik (aturan tetap PROVISIONAL). 5 donasi sandbox dijurnal (ACC-JV-2026-00001..00006), seimbang per Dana |
| ffmpeg | terpasang di image; unggahan video otomatis jadi WebM di antrean `long`; gambar jadi WebP |

## 3. Menjalankan dan memeriksa

```bash
cd /Users/ramapermadoni/Project/docker/donasi-eco3
docker compose ps                                   # semua layanan Up
# tes penuh (sekitar 1-2 menit; jalankan di latar belakang bila perintah dibatasi waktu)
docker compose exec -T backend bash -c 'cd /home/frappe/frappe-bench && bench --site uji.localhost run-tests --app donasionline 2>&1 | tail -5'
# tes satu modul
... run-tests --app donasionline --module donasionline.tests.test_video
# bangun ulang UI, lalu restart frontend agar menyajikan berkas baru
cd ui && npm run build:gabung && cd .. && docker compose restart frontend
# setelah mengubah Python/hooks: bersihkan cache, restart backend dan worker, lalu frontend
docker compose exec -T backend bash -c 'cd /home/frappe/frappe-bench && bench --site donasi.localhost clear-cache'
docker compose restart backend queue-long queue-short scheduler && sleep 7 && docker compose restart frontend
# lihat data
docker compose exec -T backend bash -c 'cd /home/frappe/frappe-bench && bench --site donasi.localhost mariadb -e "select ..."'
# periksa katalog API dan pindai rahasia
python3 tools/cek_katalog_api.py ; tools/pindai_rahasia.sh
```

Tangkapan layar tanpa peramban interaktif: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=/tmp/x.png --window-size=390,844 http://localhost:8082/...`
(catatan: viewport 390 px pada Chrome headless terpotong di kanan; itu artefak alat, bukan cacat).

## 4. Akun dan data uji

- **Desk:** user `Administrator`; kata sandi = `ADMIN_PASSWORD` di `.env` (jangan dicetak ke keluaran/berkas).
- **Donor uji:** akun donor milik pemilik; nomor WhatsApp uji dan OTP didapat dari pemilik. Kirim WA **hanya** ke nomor yang pemilik sebutkan.
- **Berkas unggah uji** (di komputer pemilik, di luar repo): `~/Downloads/banner-dummy/`
  - gambar: `banner-1-biru.png`, `banner-2-oranye.jpg`, `banner-3-ungu.png`; poster: `poster-{portrait,landscape,square}-*.png`
  - video: `video-uji.mp4` (11 MB), `video-uji-2-720p.mov`, `video-uji-3-besar-33MB.mp4`, `video-uji-4-kecil.mp4` (WebM tak lebih kecil, harus tetap MP4), `video-uji-5-melebihi-batas-90MB.mp4` (harus ditolak), `video-uji-{portrait-720x1280,landscape-1280x720,square-720x720}.mp4`
- Kunci integrasi (Midtrans, Turnstile, WhatsApp) sudah terpasang: Midtrans/Turnstile di `site_config`, WhatsApp di Pengaturan Donasi (terenkripsi). **Jangan minta ulang, jangan cetak, jangan tulis ke berkas.**

## 5. Peta QC: apa yang sudah terbukti dan apa yang belum

Legenda: **T** terbukti (ada bukti), **S** hanya tes otomatis/server (belum diklik di peramban), **B** belum diuji, **X** diketahui bermasalah.

### 5.1 Akun dan masuk
| Item | Status | Catatan |
|---|---|---|
| Daftar + OTP WhatsApp + masuk (localhost, laptop) | T | pemilik berhasil; Turnstile aktif saat itu |
| Formulir donasi terisi otomatis dari akun | T | pemilik mengonfirmasi |
| Masuk di HP (alamat selain localhost) | T | 2026-12-08, iPhone lewat Wi-Fi: OTP diminta dan diverifikasi (200 di log), Turnstile mati |
| Token CSRF untuk sesi petugas (Desk) yang membuka /akun | T | bug "Permintaan tidak valid" diperbaiki (`auth.me`); curl + 1 tes; pemilik 2026-12-08: masuk di peramban laptop normal |
| Hapus akun (anonimkan) | S | tes ada; termasuk komentar/reaksi video |
| Header Akun biru, teks/tombol putih | T | pemilik: "udah oke" |

### 5.2 Donasi dan pembayaran
| Item | Status | Catatan |
|---|---|---|
| Donasi BSI VA, dibayar di simulator, jadi Paid lewat polling | T | Rp25.000; agregat donor dan terkumpul kampanye ikut naik |
| Donasi ke kampanye asli dari halaman detail (sandbox) | T | 2026-12-08: DON-00809 Rp25.000 Paid, terkumpul kampanye naik; tombol kini menampilkan indikator "Memproses..." |
| VA bank lain (BNI/BRI/Permata/CIMB), Mandiri (biller_code + bill_key) | S | logika dan tes ada; belum dibayar satu per satu di simulator |
| QRIS, GoPay, ShopeePay | X | simulator sandbox menolak (error 116 / "Transaction is unsuccessful"); uji di produksi |
| Webhook Midtrans | B | menunggu URL publik; polling berfungsi |
| Donasi gagal/kedaluwarsa/jumlah tak cocok | S | 8 tes status pembayaran |
| Zakat bayar (sandbox) | T | 2026-12-08: DON-00815 Rp100.000 Paid, setelah cacat daftar metode diperbaiki |
| Kalkulator zakat dan Wakaf (penerusan ke nazhir) | S | belum ditelusuri di peramban |
| Rutin (jadwal donasi berulang) | S | tes ada; belum ditelusuri di UI |
| Doa/ucapan: saring otomatis (nomor, tautan, kata terlarang) | S | tes ada; kebijakan: disembunyikan diam-diam |
| Survei kepuasan | S | tes ada |

### 5.3 Konten dan Desk
| Item | Status | Catatan |
|---|---|---|
| Unggah gambar Banner dari Desk -> otomatis `.webp` | T | 3 banner; 1,3-4,6 MB jadi 17-62 KB; lebar dikecilkan pengunggah Desk ke 1024 px |
| Unggah video -> otomatis `.webm` di antrean | T | MP4 1080p 11 MB jadi ~2,3 MB; berkas lama dihapus, alamat diganti |
| Alamat lama dipulihkan bila form Desk menyimpan `.mp4` setelah konversi | S | 1 tes; sebabnya form terbuka sebelum konversi selesai |
| Berkas 90 MB ditolak (batas 50 MB; nginx 55m) | T | pemilik 2026-12-08: tidak dapat diunggah |
| Video landscape/square terunggah dan terkonversi | T | 2026-12-08: WebM 1280x720 dan 720x720 tersaji (HTTP 200), tampilan dikonfirmasi pemilik |
| Video kecil tetap MP4 | B | |
| Poster (Attach Image, 9:16) terunggah dan jadi WebP | B | |
| Buat kampanye pertama dari Desk, tampil di Beranda | T | 2026-12-08: cacat (Beranda hanya menampilkan slug contoh) diperbaiki; tampil di Chrome headless, menunggu konfirmasi pemilik. Status harus Aktif (bawaan Draf) |
| Halaman detail kampanye tanpa nama penyelenggara | T | 2026-12-08: layar kosong (initial(null)) diperbaiki; tampil di Chrome headless |
| Filter kategori di /campaigns untuk kampanye asli | T | 2026-12-08: Kategori jadi pilihan di Desk dan dipakai filter (diuji di Chrome headless) |
| Video mini tersembunyi saat form donasi terbuka | T | 2026-12-08, Chrome headless |
| Banner di Beranda berganti rapi (rasio 2:1, 1200x600) | B | |
| "Spanduk" diganti "Banner" di sidebar/nav Desk | S | lewat `translations/id.csv`; terjemahan server terbukti, tampilan belum dilihat |
| Pengaturan Fitur (saklar Turnstile, Quran Jar, Sedekah Rutin, Jejak Kebaikan) | S | 2026-12-08: tiga terakhir bawaan mati; tes ada; tampilan /akun dan Beranda belum dikonfirmasi pemilik |
| Halaman Video di iPhone: video tampil, tombol diam saat digeser | T | pemilik 2026-12-08. Mode Daya Rendah menolak autoplay: kini muncul tombol putar (terbukti di Chrome tiruan, belum di iPhone) |
| iPhone tidak memperbesar layar saat menulis komentar | T | pemilik 2026-12-08 |

### 5.4 Halaman Video (reels)
| Item | Status | Catatan |
|---|---|---|
| Video tegak memenuhi layar; landscape/square utuh di tengah area terlihat | T | pemilik 2026-12-08: oke (peramban laptop, ukuran HP) |
| Tombol Layar penuh (hanya landscape, di bawah video, rata kiri) | T | pemilik 2026-12-08: oke di laptop; putar ke lanskap otomatis masih B (hanya HP asli) |
| Sudut atas bottom navbar bersih (tanpa bayangan abu-abu) | T | pemilik 2026-12-08: oke |
| Suka/simpan/komentar setelah masuk | T | pemilik 2026-12-08, laptop dan iPhone: tercatat di data, toggle/comment_add 200. Lapor komentar belum (butuh akun kedua) |
| Tamu diajak masuk | B | pemilik mencoba di incognito, hasil belum dikabarkan |
| Bagikan (`/video?v=ID`, "Link tersalin") | B | |
| Pemutar video mengambang (dapat ditutup, per hari) dan popup beranda | S | hanya memutar video milik sendiri (bukan sedekah.id) |

### 5.5 Keamanan dan jejak merek
| Item | Status | Catatan |
|---|---|---|
| Tidak ada sebutan/gambar sedekah.id atau DT Peduli di 22 halaman | T | pindai 2026-12-03; dilakukan sebelum fitur video-sosial; ulangi |
| Berkas statis `ui/src/data/*` masih memuat sisa contoh (hanya mode demo) | X | diketahui, tidak dipakai saat konten dari server |
| XSS (nama, doa, komentar), CORS, batas laju, XFF | S | 5 tes XSS; CORS dianalisis |
| Turnstile saat aktif (daftar, OTP, donasi, survei) | T | di localhost; di HP B |
| Pindai rahasia sebelum push | T | `tools/pindai_rahasia.sh` + hook `.githooks/pre-push` |

### 5.6 Navigasi dan tampilan baru (2026-12-09)
| Item | Status | Catatan |
|---|---|---|
| Navbar bawah kaca: Beranda, Program, Video, Akun + tombol Donasi | T | pemilik: "bagus"; tombol Donasi membuka formulir (menu popup bila dinyalakan di Pengaturan Beranda), diuji Chrome headless |
| Tab Beranda: Donasi, Penyaluran, Laporan, Donatur (`?tab=`) | T | Chrome headless: isian formulir bertahan, tombol kembali, alamat lama diteruskan |
| Saklar "Menu Jalan Kebaikan aktif" (bawaan mati) | S | tes ada; tampilan lima ikon saat menyala belum dilihat |
| Halaman Donatur dan Laporan baru, disclaimer seragam | T | Chrome headless; Laporan berisi diuji dengan data tiruan di peramban. Versi /en belum dilihat. Kalimat biaya operasional menunggu persetujuan lembaga |
| Sidebar Desk berkelompok (35 DocType + 3 laporan) | T | Chrome headless; tes `test_sidebar_desk_lengkap` |
| Tombol halaman 1, 2, 3 di Donatur (>10 donasi) tidak berfungsi | X | cacat lama, belum diperbaiki |
| Pagination Donatur (10 per halaman, kolom nomor, `?hal=`) | T | 2026-12-09, Chrome headless, data asli 12 donasi dan 74 tiruan |
| Pagination bersama di tab Donatur (10/hal), Laporan (8/hal), Penyaluran (6/hal): nomor, "Ke halaman…", `?hal=`, animasi tinggi | T | 2026-12-09, Chrome headless dengan data tiruan banyak halaman; filter Penyaluran kembali ke halaman 1; `/api/laporan` kini `{items,total}` dan mendukung `offset`/`limit` (tes `test_konten_publik`) |
| Data contoh di `donasi.localhost` (hapus sebelum produksi, minta izin pemilik) | X | 6 donasi `gateway_order_id` `CONTOH-01..06` (Paid, simulasi, tanpa kampanye dan jurnal; muncul di laporan "Donasi Belum Dijurnal"); 20 Laporan Donasi dan 15 Penyaluran berjudul `[CONTOH]` (slug penyaluran `contoh-salur-*`; + berkas `contoh-*.pdf/.jpg`) |
| Tautan ke `/mitra` | X | dihapus dari Donatur atas permintaan pemilik; halaman tidak tercapai dari menu |

## 6. Cacat dan keputusan yang sudah diketahui

- **Jangan dianggap cacat baru:** QRIS/GoPay sandbox; webhook belum; jurnal tidak dibuat (disengaja, lihat 7); Quran Jar dan qurban ditunda atau disaklar; blokir pengguna komentar belum dibuat.
- **Keputusan pemilik:** doa tersembunyi diam-diam (donor tidak diberi tahu); qurban nanti; webhook polling dulu; kunci tidak diganti sekarang; komentar mencurigakan disembunyikan diam-diam, penulis tetap melihat, 3 laporan menyembunyikan.
- **Video:** orientasi dibaca dari metadata (`tegak` jika tinggi >= 1,3 x lebar; `mendatar` jika lebar >= 1,15 x tinggi). Sebelum metadata termuat video dianggap tegak, jadi video landscape bisa sesaat membesar.
- **Cache peramban 1 jam** untuk gambar; berkas yang berubah sebaiknya diganti namanya. Setelah build UI, minta pemilik Cmd+Shift+R.
- **Cache hooks:** setelah mengubah `hooks.py`, `clear-cache` lalu restart worker (tanpa itu doc_events lama dipakai).
- **Tes bocor data:** fungsi yang commit punya parameter `commit` agar tes tidak meninggalkan data. Saklar Pengaturan Fitur di `uji.localhost` harus dikembalikan ke menyala bila sebuah tes mengubahnya (tes `test_fitur_saklar` sudah memulihkan sendiri).
- **Server hanya mendengarkan 127.0.0.1:8082.** Menguji dari HP butuh terowongan/domain; Turnstile hanya jalan di hostname yang terdaftar di widget (dashboard Cloudflare, Hostname Management).
- **Akun yang masih masuk sebagai Administrator** di peramban yang sama dengan UI publik: sudah ditangani (token CSRF), tetapi perilaku "sesi petugas membuka /akun lalu OTP" patut diuji sekali.

## 7. Pengingat penutupan (wajib disampaikan)

Saat semua sprint ditutup, ingatkan pemilik: **jurnal akuntansi belum dibuat untuk donasi lunas** karena `posting_enabled = 0` sampai akuntan/ahli syariah mengesahkan aturan (Sprint 6, F2-F29). Donasi Paid yang belum dijurnal ada di laporan Desk "Donasi Belum Dijurnal"; bisa diposting susulan (idempoten). Sebutkan jumlah donasi Paid saat itu. Rincian di [SPRINT.md](SPRINT.md) bagian "Pengingat penutupan".

## 8. Aturan kerja (berlaku di sesi QC)

- Jangan klaim "selesai/lulus" tanpa menjalankan pembuktinya; sebutkan apa yang **belum** terbukti.
- Rahasia (token GitHub, Server Key Midtrans, kunci WA, secret Turnstile, cookie/sid) tidak boleh ditulis ke berkas, git, memori, atau keluaran. Pindai rahasia sebelum push. Jangan commit `.env`, `docs/lpm/`, `_draft/`, `iz.py` (gunakan `git add -A -- . ':(exclude)_draft' ':(exclude)iz.py'`).
- Token GitHub: pemilik pernah menempelkannya di chat; jika tidak ada di sesi, minta pemilik. Pakai sekali di perintah push, jangan taruh di remote atau berkas.
- Izin tetap: commit + push setiap perubahan ke `main`. Pesan commit diakhiri `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Tindakan merusak data (hapus kampanye/donasi, reset DB, hapus volume) hanya dengan persetujuan pemilik dan cadangan terlebih dulu.
- `posting_enabled` dinyalakan di `donasi.localhost` oleh pemilik (2026-12-08). Aturan akuntansi tetap PROVISIONAL; jangan nyalakan di produksi sebelum disahkan akuntan.
- Jangan meminta pemilik menempel cookie/curl yang memuat sesi; minta status dan pesan galat saja.
- Perintah yang dibatasi waktu (tes penuh ~1-2 menit): jalankan di latar belakang atau beri `timeout` besar.

## 9. Cara melaporkan temuan

Untuk tiap temuan: **ID** (QC-001...), **area**, **langkah mengulang**, **hasil yang diharapkan vs yang terjadi**, **bukti** (perintah + keluaran ringkas, atau tangkapan layar), **tingkat** (Blokir / Mayor / Minor / Kosmetik), **tindakan** (diperbaiki di commit X / menunggu keputusan pemilik / dibiarkan, alasannya).
Tabel di bagian 5 diperbarui: ubah B/S menjadi T hanya bila ada bukti. Simpan laporan sesi di `docs/QC-LAPORAN-<tanggal>.md` (tanpa data pribadi dan tanpa rahasia).

## 10. Urutan yang disarankan

1. Pastikan stack jalan dan 105 tes lulus; laporkan sebelum mengubah apa pun.
2. Selesaikan butir **B** yang sudah punya berkas uji: login di HP, video landscape/square/poster, penolakan 90 MB, video kecil tetap MP4.
3. Telusuri halaman Video di peramban (tegak, landscape, square; suka/simpan/komentar; layar penuh; navbar).
4. Buat satu kampanye uji dari Desk, lihat di Beranda, donasi VA bank lain (BNI/BRI/Mandiri) dan bayar di simulator.
5. Ulangi pindai jejak sedekah.id/dtpeduli di semua halaman setelah semua perubahan.
6. Telusuri halaman lain yang belum dilihat sejak pembersihan (Zakat, Wakaf, Rutin, Doa, Penyaluran, Artikel, Legal, /en, layar lebar).
7. Nyalakan lagi saklar Turnstile bila uji login selesai, lalu uji sekali dengan Turnstile aktif.
8. Tutup dengan laporan, pembaruan tabel bagian 5, dan pengingat bagian 7 bila sprint ditutup.
