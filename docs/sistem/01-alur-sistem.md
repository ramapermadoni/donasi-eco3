# 01. Alur Sistem (sequence)

Disegarkan 2026-11-30. Alur terimplementasi dan teruji di `tests/` (60 tes) kecuali yang ditandai. Aktor: Donatur (D), UI, API (method whitelisted; katalog lengkap di 09), DB/DocType, Gateway, ERPNext GL. UI memanggil `/api/...` lalu `apiShim.js` meneruskan ke `/api/method/donasionline.api.*`.

## 1. Masuk dengan OTP, daftar bila baru — FAKTA; pengiriman OTP nyata = belum terbukti
```mermaid
sequenceDiagram
  participant D as Donatur
  participant API as auth.*
  participant DB as Donor / Permintaan OTP / User
  D->>API: request_otp(phone)
  API->>DB: simpan hash kode (5 menit, 5 percobaan)
  API-->>D: ok (kode dikirim lewat notify; dikembalikan hanya bila dev-echo menyala)
  D->>API: verify_otp(phone, code)
  API->>DB: cocokkan hash, tandai terpakai
  alt donor sudah ada
    API-->>D: sesi login (cookie Frappe) + user + csrf_token
  else donor baru
    API-->>D: needs_register
    D->>API: register_donor(name, phone, ...)
    API->>DB: buat User (Website User) + Donor
  end
  D->>API: me() / set_avatar() / update_profile() / logout() / delete_account("HAPUS")
```

## 2. Donasi, pembayaran, lunas, jurnal — FAKTA (Midtrans sandbox dan simulator)
```mermaid
sequenceDiagram
  participant D as Donatur
  participant API as donation.* / payment.*
  participant GW as Gateway (Midtrans sandbox | simulator)
  participant DON as Donation
  participant J as journals.py (ERPNext GL)
  D->>API: donation.create(campaign, amount, ref, utm)
  API->>API: gerbang wakaf (F4) bila jenis wakaf
  API->>DON: Pending (id publik acak; min Rp3.000; kedaluwarsa 24 jam)
  API-->>D: donation_id
  D->>API: payment.create(donation_id, metode)
  API->>GW: charge (idempoten per donasi+metode)
  API-->>D: QR / nomor VA / redirect Snap
  loop polling UI
    D->>API: donation.status(id)
    API->>GW: fetch_status (maks 1x/10 dtk; cadangan webhook)
  end
  GW->>API: payment.webhook(order_id, status, tanda tangan)
  API->>API: verifikasi SHA-512 dan jumlah; order tak dikenal dijawab 200 diabaikan
  API->>DON: Pending -> Paid (maju saja, idempoten)
  DON->>DON: agregat Donor/Mitra, streak Rutin
  DON->>J: bila posting_enabled & gerbang lulus: E2 penerimaan + E3 hak amil
  J-->>DON: je_receipt, je_amil (kunci donation_ref unik)
```
Wakaf, fidyah, qurban: donasi tetap Paid dan tercatat, jurnal diblokir (laporan Donasi Belum Dijurnal).

## 3. Fee dan settlement — FAKTA mesin jurnal; pemicu otomatis dari gateway = USULAN
```mermaid
sequenceDiagram
  participant GW as Gateway / rekening koran
  participant J as journals.py
  participant GL as GL ERPNext
  GW->>J: post_fee(donasi, F)
  J->>GL: bila saldo Clearing[AMIL] >= F: Dr Beban Kanal / Cr Clearing (Dana AMIL)
  J-->>GW: selain itu fee DITAHAN (tidak pernah negatif)
  GW->>J: settle(settlement_id, daftar donasi)
  J->>GL: per Dana: Dr Bank / Cr Clearing = saldo batch (Bank Entry, cheque_no = settlement_id)
```

## 4. Doa, Amin, lonceng, moderasi — FAKTA
```mermaid
sequenceDiagram
  participant T as Tamu/Donor lain
  participant API as doa.* / notification.*
  participant O as Pemilik doa
  participant P as Petugas (Desk)
  T->>API: doa.list_doa() -> hanya Paid, ada pesan, tidak disembunyikan, nama disamarkan server
  T->>API: doa.amin(doa, delta)  (maks 10 per pelaku per doa; batas laju)
  API->>API: tambah Doa Amin
  O->>API: notification.list_notifications()
  API-->>O: {unread, items[{doa_id, aminers, total_aminers}]}
  O->>API: notification.mark_read()
  P->>API: laporan Moderasi Doa -> doa.sembunyikan(donation_id, alasan wajib)
  API->>API: Donation.doa_disembunyikan=1 (+alasan, oleh, pada); hilang dari API publik
  P->>API: doa.tampilkan(donation_id)
```

## 5. Shadaqa Rutin — FAKTA
```mermaid
sequenceDiagram
  participant D as Donor
  participant API as recurring.*
  participant S as Scheduler per jam
  D->>API: create(freq, hour, amount, ...)
  S->>API: run_due(): Donation Pending per jadwal jatuh tempo (idempoten per tanggal) + Log Pengingat
  D->>API: payment.create untuk donasi itu, lalu bayar (susulan: execute_makeup dalam jendela GRACE_DAYS)
  API->>API: on_donation_paid: streak +1, next_run maju
```

## 6. Jalan Kebaikan (misi) — FAKTA; akuntansi voucher DIBLOKIR (E18/F22)
```mermaid
sequenceDiagram
  participant D as Donor
  participant API as baik.*
  D->>API: start(misi) -> reservasi voucher dari pool (atomik)
  D->>API: claim(sesi, count) -> sesi Diklaim (tanpa Donation, tanpa jurnal)
  D->>API: release(sesi) -> reservasi dikembalikan
```
## 7. Wakaf: gerbang dan penerusan ke nazhir — FAKTA
```mermaid
sequenceDiagram
  participant D as Donatur
  participant API as donation.* / campaign.wakaf_status
  participant PET as Petugas
  participant AKT as Akuntan Donasi
  D->>API: donation.create (fund_type=wakaf)
  API->>API: Titipan: kampanye terikat Mitra bernomor BWI | Dikelola: lembaga terdaftar + nomor BWI
  API-->>D: ditolak bila tertutup, jika lolos Donation Pending lalu alur 2
  PET->>PET: Penerusan Wakaf (draft): kampanye, jumlah <= saldo titipan
  AKT->>PET: submit (wajib referensi_transfer, bukti) -> saldo titipan berkurang
  D->>API: campaign.wakaf_status(slug) -> terkumpul, diteruskan, sisa (publik)
```

## 8. Konten contoh ke konten sendiri — FAKTA
```mermaid
sequenceDiagram
  participant ADM as Pengelola
  participant KC as setup/konten_contoh
  participant UI as UI (contentLoader)
  ADM->>KC: ringkasan() lalu bersihkan(dry_run=1) lalu bersihkan(dry_run=0)
  KC->>KC: hapus/nonaktifkan item is_sample; kampanye inti dilindungi; set konten_contoh_dibersihkan
  UI->>UI: content.bundle -> bila replace=true, data statis ditimpa dan halaman detail membaca server
```
