# Yang harus diisi di server baru

Dibuat dari isian `donasi.localhost` per 2026-12-10. **Tidak berisi nilai rahasia.** Kunci sebenarnya ada di berkas lokal `_draft/kunci-server-baru.md` (tidak masuk git).

## Yang ikut otomatis saat instal (`after_install`)
Fondasi akuntansi (Company, dana, dimensi, akun bawaan), metode pembayaran, wilayah, kampanye sistem (sedekah umum, zakat, wakaf umum, fidyah), halaman legal, butir survei, dan nilai bawaan tarif/opsi Pivot. **Tanpa data contoh** (opsional: `bench --site <situs> execute donasionline.setup.demo.pasang`).

## Urutan setelah instal
1. Isi **Pengaturan Donasi** (Desk: `/desk/pengaturan-donasi`) sesuai tabel di bawah.
2. Isi **site_config** bila memakai Midtrans/Turnstile (bagian site_config).
3. Cek **Pengaturan Fitur** (bagian di bawah; bawaan sudah wajar).
4. Pilih **Penyedia pembayaran**, simpan, lalu coba satu donasi kecil.
5. Sebelum produksi: lihat daftar "Sebelum produksi".

## Pengaturan Donasi

### Dasar (wajib)

| Field | Isian lokal sekarang |
|---|---|
| Perusahaan (`company`) | `Eco Pesantren 3` |
| Peran Platform (F1) (`peran_platform`) | `A - Amil/PUB berizin` |
| Cost Center Operasional Amil (`cost_center_operasional`) | `Operasional Amil - DON` |
| Layani UI donasi dari Frappe (`serve_ui`) | `1` |
| Konten contoh sudah dibersihkan (UI memakai konten dari server) (`konten_contoh_dibersihkan`) | `1` |
| Nama lembaga penyelenggara (`org_name`) | _kosong_ |
| Email kontak/privasi (`org_email`) | _kosong_ |

### Penyedia pembayaran

| Field | Isian lokal sekarang |
|---|---|
| Penyedia pembayaran (`payment_gateway`) | `Pivot` |

### Pivot

| Field | Isian lokal sekarang |
|---|---|
| Client ID (X-MERCHANT-ID) (`pivot_client_id`) | `2316f8ac-e3d5-4706-a733-b7b170a70436` |
| Client Secret (X-MERCHANT-SECRET) (`pivot_client_secret`) | **terisi (rahasia, lihat berkas kunci lokal)** |
| Lingkungan (`pivot_environment`) | `Production` |
| Split Merchant ID (akun perusahaan penerima split) (`pivot_split_merchant_id`) | `f0fee0c2-a422-4d29-a2dd-e805584d217d` |
| Bank Virtual Account yang dibuka (`pivot_va_channels`) | `BCA,BRI,BSI,CIMB,Mandiri,Permata` (BNI dikeluarkan: ditolak Pivot, kemungkinan belum aktif) |
| Bank bertarif khusus (`pivot_va_special_channels`) | `BCA,BSI` |
| Nama pada Virtual Account (`pivot_va_name`) | _kosong_ |
| Masa berlaku VA (hari) (`pivot_va_expiry_days`) | `1` |
| Fee QRIS (%) (`pivot_fee_qris_percent`) | `0.7` |
| Fee VA umum (Rp tetap) (`pivot_fee_va_flat`) | `3000.0` |
| Fee VA bank khusus (Rp tetap) (`pivot_fee_va_special`) | `3250.0` |
| Money movement fee (%) dari nilai split (`pivot_money_movement_percent`) | `0.5` |
| Minimum transaksi QRIS (`pivot_min_qris`) | `1000.0` |
| Minimum transaksi VA (`pivot_min_va`) | `10000.0` |

### Biaya transaksi (Pivot)

| Field | Isian lokal sekarang |
|---|---|
| Biaya transaksi ditanggung oleh (`fee_penanggung`) | `Lembaga` |
| Biaya layanan donor dibulatkan naik ke kelipatan (`biaya_kelipatan`) | `1000.0` |
| Margin minimum perusahaan per transaksi (`margin_minimum`) | `0.0` |
| Biaya platform tetap per donasi (Rp) (`platform_fee_flat`) | `0.0` |
| Biaya platform (% dari nominal) (`platform_fee_percent`) | `0.0` |

### Xendit

| Field | Isian lokal sekarang |
|---|---|
| Secret API key (`xendit_secret_key`) | **terisi (rahasia, lihat berkas kunci lokal)** |
| Callback verification token (`xendit_callback_token`) | **terisi (rahasia, lihat berkas kunci lokal)** |

### Midtrans (di Pengaturan Donasi, opsional; bawaan membaca site_config)

| Field | Isian lokal sekarang |
|---|---|
| Server key (`midtrans_server_key`) | _kosong_ |
| Client key (publik) (`midtrans_client_key`) | _kosong_ |
| Mode produksi (`midtrans_production`) | `0` |

### WhatsApp / OTP

| Field | Isian lokal sekarang |
|---|---|
| Kanal OTP (`otp_channel`) | `WhatsApp` |
| Teks OTP (`otp_message`) | _kosong_ |
| WA Gateway URL (https) (`wa_url`) | **terisi (rahasia, lihat berkas kunci lokal)** |
| WA Gateway token (`wa_token`) | **terisi (rahasia, lihat berkas kunci lokal)** |
| Nama header otorisasi (`wa_auth_header`) | **terisi (rahasia, lihat berkas kunci lokal)** |
| Badan JSON (`wa_body`) | **terisi (rahasia, lihat berkas kunci lokal)** |

### Akuntansi

| Field | Isian lokal sekarang |
|---|---|
| Aktifkan posting jurnal otomatis (`posting_enabled`) | `1` |
| Hak Amil dari Zakat (%) (`h_zakat`) | `12.5` |
| Hak Amil dari Infak/Sedekah Tanpa Pembatasan (%) (`h_infak`) | `10.0` |

## site_config (`sites/<situs>/site_config.json`)

| Kunci | Isian lokal |
|---|---|
| `midtrans_client_key` | **terisi (rahasia/kunci)** |
| `midtrans_enabled` | `1` |
| `midtrans_production` | `0` |
| `midtrans_server_key` | **terisi (rahasia/kunci)** |
| `turnstile_secret_key` | **terisi (rahasia/kunci)** |
| `turnstile_site_key` | **terisi (rahasia/kunci)** |

## Pengaturan Fitur (bawaan sudah sesuai; ubah bila perlu)

| Saklar | Nilai lokal |
|---|---|
| Cloudflare Turnstile aktif (`turnstile_aktif`) | `0` |
| Quran Jar aktif (`quran_jar_aktif`) | `0` |
| Menu Jalan Kebaikan aktif (`jalan_kebaikan_aktif`) | `0` |
| Ajakan Sedekah Rutin aktif (`sedekah_rutin_aktif`) | `0` |
| Banner Jejak Kebaikan aktif (`jejak_kebaikan_aktif`) | `0` |
| Donasi internasional (USD) aktif (`donasi_internasional_aktif`) | `0` |
| Qurban aktif (`qurban_aktif`) | `0` |
| Video mini melayang & popup video harian (`video_mini_aktif`) | `1` |
| Ajakan "Daftar" untuk pengunjung (`ajakan_daftar_aktif`) | `1` |
| Popup Aamiin-kan doa (`popup_aamiin_aktif`) | `1` |

## Sebelum produksi
- **Posting jurnal** (`posting_enabled`): di lokal menyala, di instal baru **mati**. Aturan jurnal masih **PROVISIONAL**, belum disetujui akuntan. Jurnal untuk biaya layanan, split, dan fee Pivot **belum dibuat**.
- **Pivot:** pastikan lingkungan sesuai kunci (kunci Production = `Production`; tarif Pivot di pengaturan harus cocok dengan kesepakatan). Cocokkan fee nyata di dashboard Pivot dengan hitungan setelah uji pertama. Pivot tidak memakai webhook (status dicek berkala).
- **Xendit:** isi URL webhook Invoice di dashboard Xendit: `https://<domain>/api/method/donasionline.api.payment.webhook_xendit`, dan Callback verification token sama dengan yang di Pengaturan Donasi.
- **Midtrans:** `midtrans_production` harus sesuai kunci; notifikasi ke `.../api/method/donasionline.api.payment.webhook`.
- **Turnstile:** aktifkan sebelum situs publik (saklar di Pengaturan Fitur + kunci di site_config).
- **Simulasi lunas** otomatis mati bila penyedia berlingkungan produksi.
- **Token GitHub dan kunci yang pernah terkirim lewat chat:** rotasi/cabut.
