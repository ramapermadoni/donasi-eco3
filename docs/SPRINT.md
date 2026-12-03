# Backlog Sprint donasi-eco3

Dibuat 2026-11-30 dari dokumen 08 (celah) dan 09 (katalog API). Konteks penting: **DocType (±37) dan API (±70 method) sudah dibangun dan teruji (60 tes)**. Sprint di bawah menutup celah yang tersisa, bukan membangun dari nol.
Ukuran: S ≤ 0,5 hari, M ≈ 1–2 hari, L > 2 hari. "Butuh pemilik" = tak bisa jalan tanpa keputusan/akses dari pemilik.

## Kemajuan (diperbarui 2026-11-30, akhir sesi 1)
Status: SELESAI / SEBAGIAN / MENUNGGU (butuh pemilik atau pihak luar) / DITUNDA. Tes: 92 lulus (`uji.localhost`).
| ID | Status | Catatan |
|---|---|---|
| 1.1 | SELESAI (terbatas) | tangkapan layar headless Chrome Beranda, Wakaf, Doa, Detail Kampanye, Akun dilihat. Temuan: logo/gambar bermerek "sedekah.id" dan "dtpeduli" tertanam di gambar konten contoh (hilang hanya lewat penggantian konten, 4.5); popup video Beranda hitam tanpa internet; tampilan Akun dan Wakaf bersih bermerek "donasi". Viewport 390px pada Chrome headless terpotong di kanan (artefak alat, bukan dinilai cacat); desktop dan /en belum ditelusuri; 2026-12-03: desktop dan /en ditelusuri: 31 teks UI masih menyebut "sedekah.id" (banner daftar, legal, dll.) -> diganti "donasi"; angka terkumpul kampanye contoh (Rp445 jt) masih angka statis situs asal sampai konten contoh dibersihkan; pemutar video mengambang menutupi kartu |
| 1.2 | SELESAI | `setup/demo.py` pasang/lepas idempoten, 2 tes |
| 1.3 | SELESAI | `docs/DEMO.md` |
| 1.4 | SELESAI | 2026-12-03 atas izin pemilik, setelah cadangan (`donasi-eco3-backup/20261203_211112`, di luar repo): 24 penyaluran, 30 artikel, 12 video, 5 banner, 55 kampanye, 22 mitra contoh dihapus; gambar kampanye inti dan ikon/gambar misi/hadiah yang menunjuk sedekah.id dikosongkan/diganti; halaman Teman dari server; pemindaian 22 halaman UI tanpa sebutan sedekah.id/dtpeduli |
| 2.1 | SELESAI (VA) / DITUNDA (QRIS) | 2026-12-03: donasi pemilik via BSI VA (Core API) dibayar di simulator, Paid lewat polling, agregat donor dan terkumpul kampanye ikut naik. QRIS/GoPay tidak aktif di akun sandbox ini (simulator menolak); uji QRIS di produksi dengan nominal kecil |
| 2.2 | SEBAGIAN | BSI dan Mandiri dipindah ke Core API (tanpa Snap); Snap tinggal untuk GoPay/ShopeePay yang tak aktif di sandbox |
| 2.3 | DITUNDA | sampai ada URL publik; polling berfungsi |
| 2.4 | MENUNGGU | pemilik memilih tidak mengganti kunci sekarang |
| 2.5 | SELESAI | 8 tes status pembayaran |
| 3.1 | SELESAI | kanal WhatsApp |
| 3.2 | SELESAI | OTP terkirim via WA, daftar + masuk lewat UI berhasil oleh pemilik (2026-12-03); 6 tes pengiriman |
| 3.3 | SELESAI | dev-echo mati di `donasi.localhost`, tes kode tak bocor |
| 3.4 | SELESAI (keputusan) | diam-diam |
| 4.1 | SELESAI | misi dari server; gamifikasi sudah dari server; tes |
| 4.2 | DITUNDA | pemilik: qurban nanti |
| 4.3 | SELESAI | terjemahan kampanye dari server lewat bundle (aktif setelah pembersihan konten contoh); tes |
| 4.4 | SELESAI (keputusan) | method tanpa rute dibiarkan, tercatat di 09 |
| 4.5 | MENUNGGU | konten asli + tinjauan hukum |
| 5.1 | SELESAI | `doa_filter`, 3 tes |
| 5.2 | SELESAI | Turnstile; pendaftaran lewat UI di localhost lolos (widget bekerja di browser pemilik) |
| 5.3 | SELESAI | 5 tes XSS |
| 5.4 | SELESAI | audit di 06; temuan: register_donor tanpa bukti kepemilikan nomor (dicatat), Turnstile ditambahkan |
| 5.5 | SELESAI | diuji (XFF tak dipercaya); catatan produksi di 06/DEPLOY |
| 5.6 | SELESAI | `tools/pindai_rahasia.sh` + `.githooks/pre-push` |
| 5.7 | SELESAI (analisis) | CORS diuji: origin yang diizinkan (`allow_cors`) mendapat header + credentials, origin asing tidak. Cookie sesi Frappe `SameSite=Lax`: mode UI terpisah hanya bisa login bila UI dan API satu situs (mis. ui.domain.org + api.domain.org) atau lewat reverse proxy `/api`; beda domain tidak akan mempertahankan login (dicatat di README/DEPLOY) |
| 6.1–6.7 | MENUNGGU | seluruh Sprint 6 menunggu akuntan (F2–F29) |
| 7.1 | DIGANTI | bagian tambahan 04 ditulis tangan; generator tidak dijalankan agar arsip 05 tidak tertimpa |
| 7.2 | SELESAI | tabel modul 00 |
| 7.3 | SELESAI | `tools/cek_katalog_api.py` dijalankan oleh hook pre-push |
| 7.4 | SELESAI (tertulis) | `docs/DEPLOY.md`; jalur bench belum diuji di bench bersih |
| 7.5 | SELESAI | volume lama dihapus |
| 7.6 | SELESAI | digest sudah di-pin di Dockerfile dan README (2026-11-22) |

## Pengingat penutupan (permintaan pemilik 2026-12-03)
Setelah semua sprint selesai, INGATKAN pemilik: jurnal akuntansi belum dibuat untuk donasi yang sudah lunas karena `posting_enabled = 0` sampai akuntan mengesahkan aturan (Sprint 6). Donasi tersebut ada di laporan Desk "Donasi Belum Dijurnal" dan diposting susulan setelah aturan disahkan.

## Sprint 1 — Verifikasi nyata UI dan siap tampil
Tujuan: apa yang ditampilkan ke orang lain sudah dilihat dan bersih.
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 1.1 | Telusuri UI di browser (Beranda, kampanye, donasi, wakaf, doa, akun, /en) dan catat cacat visual/fungsi | M | daftar cacat bertangkapan layar; yang sepele diperbaiki; 2026-12-03: desktop dan /en ditelusuri: 31 teks UI masih menyebut "sedekah.id" (banner daftar, legal, dll.) -> diganti "donasi"; angka terkumpul kampanye contoh (Rp445 jt) masih angka statis situs asal sampai konten contoh dibersihkan; pemutar video mengambang menutupi kartu |
| 1.2 | Seeder data demo (donasi Paid berisi doa, satu nazhir contoh bernomor palsu berlabel, wakaf terbuka) yang idempoten dan dapat dihapus | M | satu perintah memasang/melepas data demo; tes |
| 1.3 | Mode bayar instan untuk demo (`terapkan_midtrans.sh --matikan` + `simulate_paid` dari UI petugas) terdokumentasi | S | langkah demo di `docs/DEMO.md` |
| 1.4 | SELESAI | 2026-12-03 atas izin pemilik, setelah cadangan (`donasi-eco3-backup/20261203_211112`, di luar repo): 24 penyaluran, 30 artikel, 12 video, 5 banner, 55 kampanye, 22 mitra contoh dihapus; gambar kampanye inti dan ikon/gambar misi/hadiah yang menunjuk sedekah.id dikosongkan/diganti; halaman Teman dari server; pemindaian 22 halaman UI tanpa sebutan sedekah.id/dtpeduli |

## Sprint 2 — Pembayaran nyata (sandbox)
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 2.1 | SELESAI (VA) / DITUNDA (QRIS) | 2026-12-03: donasi pemilik via BSI VA (Core API) dibayar di simulator, Paid lewat polling, agregat donor dan terkumpul kampanye ikut naik. QRIS/GoPay tidak aktif di akun sandbox ini (simulator menolak); uji QRIS di produksi dengan nominal kecil |
| 2.2 | SEBAGIAN | BSI dan Mandiri dipindah ke Core API (tanpa Snap); Snap tinggal untuk GoPay/ShopeePay yang tak aktif di sandbox |
| 2.3 | Webhook Midtrans benar-benar sampai (terowongan publik stabil / domain) | M | donasi lunas tanpa polling; log notifikasi Midtrans sukses |
| 2.4 | Ganti kredensial: Server Key sandbox baru, kosongkan URL notifikasi lama, token GitHub dicabut | S | **Butuh pemilik** |
| 2.5 | Tes penanganan status gagal/kedaluwarsa/jumlah tak cocok dari Midtrans | S | tes otomatis |

## Sprint 3 — Notifikasi dan OTP
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 3.1 | Pilih kanal OTP/pengingat (WA gateway atau email) | S | **Butuh pemilik** (kanal + kunci) |
| 3.2 | SELESAI | OTP terkirim via WA, daftar + masuk lewat UI berhasil oleh pemilik (2026-12-03); 6 tes pengiriman |
| 3.3 | Matikan `donasionline_otp_dev_echo` di konfigurasi produksi, tes bahwa kode tak bocor | S | tes |
| 3.4 | Pemberitahuan ke donor bila doanya disembunyikan (kebijakan dulu) | S | **Butuh pemilik** (kebijakan) |

## Sprint 4 — Konten dan halaman statis
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 4.1 | Sambungkan gamifikasi (level, hadiah) dan daftar misi Jalan Kebaikan ke server (`gamification.get`, `baik.missions` sudah ada) | M | halaman tidak lagi memakai berkas statis; tes |
| 4.2 | Qurban: putuskan ditunda atau dibuka; bila ditunda, nonaktifkan rute UI | S | **Butuh pemilik** |
| 4.3 | Teks kampanye berbahasa Inggris dari server | M | |
| 4.4 | Rutekan method tanpa rute: `mitra_list/detail`, `banners`, `quran_jar`, `video_list`, `payment.instructions` (pakai bila halaman membutuhkan) | S | tiap method dipakai UI atau dihapus |
| 4.5 | Isi konten milik sendiri (kampanye, mitra/nazhir sebenarnya, penyaluran, artikel, legal) | L | **Butuh pemilik** (bahan), halaman Legal ditinjau penasihat hukum |

## Sprint 5 — Keamanan dan kualitas
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 5.1 | Penyaringan otomatis doa (nomor telepon, tautan, kata terlarang) yang menyembunyikan/menandai untuk moderasi | M | tes dengan sampel |
| 5.2 | SELESAI | Turnstile; pendaftaran lewat UI di localhost lolos (widget bekerja di browser pemilik) |
| 5.3 | Tes XSS: payload `<script>` di deskripsi, artikel, legal, doa | S | tes lulus |
| 5.4 | Audit `ignore_permissions=True`: tiap method tamu punya validasi dan batas laju terdokumentasi | M | tabel hasil audit + perbaikan |
| 5.5 | Penerusan IP asli di nginx agar batas laju per-IP benar | S | tes di dev mirip produksi |
| 5.6 | Pemindai rahasia otomatis (hook pra-push atau CI) menggantikan prosedur manual | S | |
| 5.7 | SELESAI (analisis) | CORS diuji: origin yang diizinkan (`allow_cors`) mendapat header + credentials, origin asing tidak. Cookie sesi Frappe `SameSite=Lax`: mode UI terpisah hanya bisa login bila UI dan API satu situs (mis. ui.domain.org + api.domain.org) atau lewat reverse proxy `/api`; beda domain tidak akan mempertahankan login (dicatat di README/DEPLOY) |

## Sprint 6 — Akuntansi (bergantung keputusan akuntan)
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 6.1 | Sesi keputusan F2–F29 bersama akuntan/ahli syariah (gunakan PDF isian) | M | **Butuh pemilik/akuntan**; hasil di `docs/KEPUTUSAN.md` |
| 6.2 | Aturan jurnal wakaf titipan (kewajiban) dan penerusan; fidyah (F13); qurban (F23) | L | jurnal + tes properti per Dana |
| 6.3 | Fee penerusan (F25): hitung, catat, jurnal | M | |
| 6.4 | Pemicu E4 (fee) dan E5 (settlement): impor laporan/rekening koran gateway, penjadwal | L | settlement terposting dari data gateway |
| 6.5 | Posting donasi lama yang belum dijurnal (susulan) setelah aturan final | M | laporan Donasi Belum Dijurnal kosong untuk jenis yang sudah punya aturan |
| 6.6 | Aktifkan `posting_enabled` di produksi | S | hanya setelah 6.1 dan peninjauan akuntan |
| 6.7 | Refund (E10), penyaluran (E6) | L | tentukan perlu/tidak |

## Sprint 7 — Dokumentasi dan penerapan produksi
| ID | Tugas | Ukuran | Selesai bila |
|---|---|---|---|
| 7.1 | Masukkan tambahan DocType baru ke `tools/spec_doctypes.py` agar 04 dihasilkan lengkap; arsipkan 05 | S | skrip menghasilkan 04 termasuk Penerusan Wakaf |
| 7.2 | Segarkan tabel modul di `00-ringkasan` | S | |
| 7.3 | SELESAI | `tools/cek_katalog_api.py` dijalankan oleh hook pre-push |
| 7.4 | Panduan penerapan ke bench Frappe produksi: `get-app`, `install-app`, migrasi, patch, `bench build`, cadangan, pembaruan | M | uji pada bench bersih |
| 7.5 | Hapus volume Docker lama `sedekah-erp_*` | S | **Butuh pemilik** |
| 7.6 | Pin digest image dan catat di README | S | |
