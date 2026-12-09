# Penerapan ke bench Frappe produksi

Status: jalur **Docker** (Dockerfile + compose di repo ini) sudah dipakai dan diuji. Jalur **bench tanpa Docker** di bawah disusun dari struktur app dan Dockerfile, **belum diuji pada bench bersih**; jalankan dulu di server staging.

## Prasyarat
- Frappe 16 + ERPNext 16 (diuji: frappe 16.56.0, erpnext 16.55.0, Python 3.14; image di-pin digest di `Dockerfile`).
- MariaDB 11.8, Redis, nginx (bawaan bench/Docker Frappe), HTTPS dengan domain sendiri.
- App `donasionline` ada di `apps/donasionline` pada repo ini (bukan di akar repo, jadi `bench get-app <url-repo>` langsung TIDAK cocok).

## Opsi A: Docker (diuji)
1. `docker build -t donasi-eco3:local .` lalu isi `.env` (`COMPOSE_PROJECT_NAME`, `SITE_NAME`, `HTTP_PORT`, kata sandi DB; `.env` tidak masuk git).
2. `docker compose up -d`, lalu `docker compose restart frontend`.
3. Untuk produksi: pasang reverse proxy HTTPS di depan nginx stack, dan atur penerusan IP asli (lihat 06 bagian "IP klien").

## Opsi B: bench biasa (belum diuji)
```
sudo apt-get install -y ffmpeg   # konversi video unggahan ke WebM (antrean long)
# di server bench, dari folder bench
git clone --depth 1 https://github.com/ramapermadoni/donasi-eco3.git /tmp/donasi
cp -r /tmp/donasi/apps/donasionline apps/donasionline
./env/bin/pip install -e apps/donasionline        # atau: uv pip install --python env/bin/python -e apps/donasionline
echo donasionline >> sites/apps.txt
bench --site SITE install-app donasionline
bench --site SITE migrate
bench restart
```
UI Vue hasil build sudah ada di `apps/donasionline/donasionline/public/ui` (ikut repo). Rebuild hanya bila UI diubah: `cd ui && npm ci && npm run build:gabung`, lalu commit hasilnya.

## Opsi C: `bench get-app` (repo khusus app)
Folder app diterbitkan ke repo sendiri (mis. `donasionline`, riwayat commit ikut) dengan `tools/rilis_app.sh [URL_REPO]` (memakai kredensial git yang sudah tersimpan; URL boleh memuat token, atau isi variabel `RILIS_URL`) setiap kali ada versi baru. Di server:
```
sudo apt-get install -y ffmpeg
bench get-app https://github.com/AKUN/donasionline      # repo private: pakai kunci SSH/token di server
bench --site SITE install-app donasionline
bench --site SITE migrate && bench restart
```
Diuji 2026-12-09 di bench bersih (image Frappe 16.56 + ERPNext 16.55, database baru): get-app, new-site, install-app berhasil; sidebar Desk dan API terbentuk. ERPNext harus sudah terpasang di site, dan `ffmpeg` dipasang sendiri karena get-app tidak menginstalnya.

## UI di domain terpisah
Cookie sesi Frappe `SameSite=Lax`. UI terpisah hanya mempertahankan login bila satu situs dengan API (subdomain dari domain yang sama) atau API diproksikan di bawah domain UI (`/api` -> Frappe, `VITE_API_BASE` kosong). Isi `allow_cors` dengan origin UI. Tambahkan domain UI ke widget Turnstile.

## Konfigurasi site (site_config.json, rahasia, tidak masuk git)
| Kunci | Fungsi |
|---|---|
| `midtrans_enabled`, `midtrans_production`, `midtrans_server_key`, `midtrans_client_key` | gateway Midtrans; atur lewat `tools/terapkan_midtrans.sh` (menguji kunci dulu). Produksi: `midtrans_production` = 1 dan kunci `Mid-server-...` |
| `turnstile_site_key`, `turnstile_secret_key` | anti-bot Cloudflare Turnstile (kosong = nonaktif). Daftarkan domain produksi di dashboard Turnstile |
| `donasionline_otp_dev_echo` | **harus 0 atau tidak ada di produksi** (bila 1, kode OTP dikembalikan ke browser) |
| `allow_cors` | hanya bila UI dilayani dari domain lain |
| `max_file_size` | batas unggah Desk dalam byte; dipakai 52428800 (50 MB). nginx `client_max_body_size` harus sedikit lebih besar (compose: `CLIENT_MAX_BODY_SIZE: 55m`) |

Setelah mengubah site_config: mulai ulang backend (dan frontend bila memakai Docker).

## Media unggahan
Gambar PNG/JPG/BMP/TIFF yang diunggah ke DocType konten otomatis menjadi WebP (maks 2000 px); video MP4/MOV/M4V/AVI/MKV dikonversi ke WebM (VP9 + Opus, lebar maks 1280 px) di antrean `long` dengan ffmpeg, lalu alamat di dokumen diganti otomatis. Worker antrean `long` harus berjalan. Tanpa ffmpeg, video dibiarkan apa adanya (tercatat di log).

## Pengaturan lewat Desk (Pengaturan Donasi)
- Identitas lembaga (`org_*`), `legal_approved` setelah halaman Legal ditinjau penasihat hukum.
- Kanal OTP/pengingat: `otp_channel`, `wa_url` (HTTPS), `wa_token` (password terenkripsi), `wa_auth_header`, `wa_body` (templat JSON berisi `{phone}` dan `{message}`).
- Nazhir: `nazhir_terdaftar` + `nazhir_no_bwi` (mode Dikelola) atau nomor BWI per Mitra (mode Titipan).
- Akuntansi: `posting_enabled` tetap 0 sampai aturan akuntansi disahkan akuntan (lihat docs/KEPUTUSAN.md).
- Peran: Petugas Donasi, Akuntan Donasi (dibuat saat install); beri ke pengguna yang tepat.

## Daftar periksa sebelum live
1. `donasionline_otp_dev_echo` mati; OTP nyata diterima di ponsel uji.
2. Kunci Midtrans produksi dipasang; Notification URL di dashboard Midtrans = `https://DOMAIN/api/method/donasionline.api.payment.webhook`; satu transaksi nyata nominal kecil dibuktikan lunas.
3. Turnstile aktif dan domain terdaftar; donasi dan OTP dari UI lolos.
4. Konten contoh dibersihkan (docs/KONTEN-CONTOH.md) setelah cadangan DB; konten sendiri terisi; gambar tidak lagi hotlink ke situs lain.
5. Halaman Legal disetujui (`legal_approved`); izin lembaga (LAZ/BAZNAS/PUB) dan nazhir BWI terdokumentasi.
6. Penerusan IP asli dari proxy diatur (batas laju per IP benar).
7. Cadangan database terjadwal dan uji pemulihan.
8. `bench --site SITE run-tests --app donasionline` lulus di staging (jangan di produksi).

## Pembaruan
Ambil perubahan app, `bench --site SITE migrate`, `bench restart` (Docker: rebuild image, `docker compose up -d`, `docker compose restart frontend`). Patch di `patches.txt` berjalan otomatis saat migrate. Cadangkan DB sebelum migrate.

> Daftar lengkap isian yang harus diisi di server baru: [PENGISIAN-SERVER.md](PENGISIAN-SERVER.md).

## Penyedia pembayaran (Midtrans / Xendit / Pivot)

Pilih di **Pengaturan Donasi > Pembayaran > Penyedia pembayaran**; bagian isian muncul sesuai pilihan.

- **Midtrans**: server key (boleh kosong bila `midtrans_server_key` ada di site_config), client key, mode produksi. Webhook: `/api/method/donasionline.api.payment.webhook` (tanda tangan SHA-512).
- **Xendit**: Secret API key (`xnd_development_…` = test, `xnd_production_…` = produksi; mode mengikuti awalan) dan Callback verification token (Dashboard > Settings > Developers). Isi URL webhook **Invoice** di dashboard Xendit: `https://<domain>/api/method/donasionline.api.payment.webhook_xendit`. Webhook dicek lewat header `x-callback-token`, dan status lunas dikonfirmasi ulang ke API Xendit sebelum dipercaya.
- **Simulator**: tanpa uang sungguhan; tombol simulasi lunas hanya ada di mode non-produksi.
- Kosong = perilaku lama (Midtrans bila `midtrans_enabled` di site_config, selain itu Simulator).
- Tanpa URL publik, status tetap terbarui lewat pengecekan berkala saat donor membuka halaman donasi.
- Xendit memakai halaman bayar Xendit (Invoice v2); kanal dibatasi sesuai metode yang dipilih donor bila ada padanannya (QRIS, BNI, BRI, Permata, BSI, Mandiri, ShopeePay), selain itu semua kanal tampil. GoPay tidak ada di Xendit.
- Kode Xendit baru diuji dengan respons tiruan; belum dicoba ke sandbox nyata (menunggu key test).
- **Pivot** (QRIS + Virtual Account, tanpa e-wallet): isi Client ID, Client Secret, lingkungan (Staging/Production) dan **ID merchant akun utama** (tujuan split = perusahaan) di Pengaturan Donasi. Tidak ada webhook: status lunas dicek berkala lewat API saat halaman donasi dibuka.
  - **Siapa menanggung biaya** (`Biaya transaksi ditanggung oleh`): *Lembaga* (donor bayar nominal; biaya dipotong dari dana lewat split), *Donor* (donor bayar nominal + biaya layanan dibulatkan ke kelipatan Rp1.000, lembaga menerima utuh), *Donor memilih* (bawaan lembaga; muncul kotak centang "bantu tanggung biaya" di form donasi).
  - Nilai split = biaya layanan/potongan yang masuk ke akun utama; fee Pivot dan money movement fee (0,5% dari nilai split) dipotong dari akun utama, jadi rumus memastikan bersih perusahaan >= margin minimum (bawaan 0: lembaga nirlaba, perusahaan hanya menutup biaya). Tarif (QRIS 0,7%, VA Rp3.000/Rp3.250 BCA & BSI) disalin dari kesepakatan Pivot; ubah di pengaturan bila berubah. Isian tarif yang 0 dianggap belum diisi dan memakai nilai bawaan ini.
  - **Bank Virtual Account yang dibuka** menentukan bank mana yang tampil ke donatur. Bank yang belum aktif di akun Pivot (galat 400 "downstream provider") cukup dihapus dari daftar itu.
  - Sudah dicoba ke API Production: token, pembuatan QRIS dan VA BSI, serta pembacaan status. Bank BNI ditolak Pivot (kemungkinan belum aktif di akun). Pembayaran sampai lunas dan kecocokan split/fee belum terbukti. Acuan: implementasi di proyek erp-dtinsani.
  - Pembukuan: lihat `docs/sistem/07` (bagian Pivot dengan split), menu **Catat Settlement** di daftar Donation, dan laporan **Rekap Split Pivot**. **Jurnal akuntansi untuk biaya layanan/split belum dibuat** (perlu persetujuan akuntan; aturan jurnal masih PROVISIONAL).

## Panduan pengelolaan di Desk
Halaman **Panduan** (Desk: `/desk/panduan-donasi`, juga item pertama di sidebar Donasi Online) berisi panduan per modul dengan pencarian topik, checklist go-live, dan tabel masalah umum. Isinya statis di `donasi_online/page/panduan_donasi/panduan_donasi.js`; ubah isi di sana bila fitur berubah.
