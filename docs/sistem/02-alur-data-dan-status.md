# 02. Alur Data dan Mesin Status

Disegarkan 2026-11-30. Katalog endpoint dan DocType yang ditulis: lihat 09.

Status hanya boleh **maju**; transisi yang tidak tercantum ditolak atau diabaikan (idempoten). FAKTA = ada di kode; tes yang menjaganya disebut.

## Donation (`status`) — FAKTA
```mermaid
stateDiagram-v2
  [*] --> Pending: donation.create
  Pending --> Paid: webhook settlement / polling status / mark_paid (idempoten)
  Pending --> Failed: webhook deny/cancel/failure
  Pending --> Expired: webhook expire atau lewat expired_at (24 jam, saat status dibaca)
  Paid --> Refunded: DITUNDA (E10)
```
Donation juga membawa: `donor` (bila login), `mitra`/`ref`/`utm_*` (atribusi), `message` (doa), `amin_count` (turunan), `doa_disembunyikan` + alasan/oleh/pada (moderasi, tidak mengubah status), `recurring_schedule` (bila dari Rutin).

Penanda turunan pada Donation: `je_receipt` (E2), `je_amil` (E3), `fee_status` (Belum ada/Ditahan/Diposting, E4), `settled` + `settlement_id` (E5). Donation Paid yang gerbangnya tertutup tetap Paid tanpa jurnal; jurnal dapat diposting kemudian (idempoten) setelah `posting_enabled`.

## Permintaan Pembayaran — FAKTA
`pending -> paid | failed | expired`. `paid` final (webhook ulang = noop). Pembayaran baru untuk donasi yang bukan Pending ditolak. Permintaan identik (donasi+metode, pending) mengembalikan permintaan yang sama.

## Permintaan OTP — FAKTA
`dibuat -> terpakai` atau `kedaluwarsa` (5 menit) atau `terkunci` (5 percobaan salah; kode benar pun ditolak sesudahnya).

## Sesi Kebaikan — FAKTA
`Aktif -> Diklaim | Dilepas | Kedaluwarsa`. Reservasi pool dikurangi saat start; dikembalikan saat Dilepas/Kedaluwarsa; tak dikembalikan saat Diklaim.

## Jadwal Rutin — FAKTA
`Aktif <-> Dijeda`, `Aktif|Dijeda -> Dibatalkan` (final). Eksekusi per tanggal: `Dibuat -> Dibayar`.

## Penerusan Wakaf — FAKTA (DocType submittable)
`Draft -> Submitted -> Cancelled`. Validasi: kampanye bertipe wakaf, terikat Mitra bernomor nazhir BWI, jumlah > 0, tanggal bukan masa depan, jumlah <= saldo titipan. `before_submit` mewajibkan `referensi_transfer`. Saldo titipan kampanye = jumlah Donation Paid kampanye itu dikurangi Penerusan Wakaf Submitted (dihitung ulang, bukan counter). Nilai bruto; fee (F25) dan jurnal belum ada.

## Gerbang wakaf — FAKTA
Per kampanye (`wakaf_mode`): Titipan ke nazhir mitra (bawaan; kosong/tak dikenal = Titipan) butuh Mitra bernomor `nazhir_no_bwi`; Dikelola lembaga butuh `Pengaturan Donasi.nazhir_terdaftar` + `nazhir_no_bwi`. Gerbang diperiksa di `donation.create`; donasi yang lolos tetap tercatat meski jurnalnya diblokir.

## Klaim Hadiah — USULAN (status `Diajukan -> Dikirim -> Selesai | Dibatalkan` diubah petugas di Desk; belum ada UI/aturan transisi di kode)

## Aliran data utama
1. Konten (kampanye, penyaluran, artikel, mitra, metode bayar...) -> impor snapshot (`setup/import_snapshot.py`) atau Desk -> method baca publik.
2. Transaksi: UI -> `donation.create` -> Donation -> `payment.create` -> Permintaan Pembayaran -> webhook -> Donation Paid -> (gerbang) -> Journal Entry per Dana -> laporan ERPNext.
3. Konten contoh: item `is_sample` dibersihkan lewat `konten_contoh.bersihkan` (default dry-run); setelah `konten_contoh_dibersihkan`, `content.bundle` membuat UI membaca konten dari server, dan impor snapshot tidak membuat ulang item contoh.
4. Doa: Donation Paid dengan `message` dan tidak `doa_disembunyikan` -> `doa.list_doa` (nama disamarkan server). Moderasi memengaruhi tampilan saja.
5. Agregat (Donor.total_*, Mitra.total_raised, Donation.amin_count, nominal terkumpul dan persen kampanye) dihitung ulang dari Donation Paid / Doa Amin, bukan disimpan sebagai sumber kebenaran.
