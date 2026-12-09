# 07. Integrasi Platform dengan Keuangan (PSAK 409/401)

Disegarkan 2026-11-30.

Semua aturan akuntansi berstatus **USULAN/PROVISIONAL** sampai akuntan/ahli syariah menjawab F1-F29 (`docs/psak/`). Posting otomatis mati bawaan (`Pengaturan Donasi.posting_enabled = 0`).

## Pemetaan data platform -> jurnal (FAKTA di kode)
| Platform | Efek keuangan |
|---|---|
| Donation Pending | tidak ada jurnal (E1) |
| Donation Paid | E2: Dr Clearing[gateway] / Cr 4-1100|4-1200 (zakat), 4-2100 (infak bebas), 4-2200 (infak terikat) — dimensi Dana, Program (Cost Center), Kampanye |
| setelah E2 | E3: hak amil (`h_zakat` 12,5% provisional, `h_infak` 0): pasangan beban penyaluran/penghasilan bagian amil + pindah clearing antar-Dana |
| fee gateway | E4: beban Dana Amil, ditahan bila saldo clearing AMIL kurang |
| settlement | E5: per Dana Dr Bank / Cr Clearing |
| Doa, Amin, survei, misi, gamifikasi, rutin (jadwal) | tidak ada jurnal |
| Jalan Kebaikan klaim voucher | **tidak ada Donation dan tidak ada jurnal** (E18 diblokir sampai F22) |
| Rutin | Donation per eksekusi mengikuti aturan donasi biasa |
| Donation Paid jenis wakaf, fidyah, qurban | **dicatat penuh, tanpa jurnal** (`journals.BLOCKED_FUND_TYPES`); tampil di laporan Donasi Belum Dijurnal |
| Penerusan Wakaf (submit) | **tanpa jurnal**; hanya mengurangi saldo titipan di laporan Saldo Titipan Wakaf; nilai bruto |
| Doa, moderasi doa, konten contoh | tidak ada jurnal |

## Gerbang H.1 (di `journals.check_gate`)
`posting_enabled`, model A (F1), jenis dana bukan wakaf/fidyah/qurban (blokir jurnal; donasi tetap tercatat), program wajib, kampanye wajib untuk infak terikat, jumlah > 0. Pelanggaran -> `PostingBlocked`; Donation tetap tercatat dan dapat diposting ulang setelah gerbang dibuka.

## Pivot dengan split (PROVISIONAL, belum disetujui akuntan)

Pivot memecah pembayaran: sebagian (split) langsung masuk ke akun utama perusahaan, sisanya ke akun lembaga. Perlakuan jurnal:

| Siapa menanggung | Donor bayar | Split ke perusahaan | Jurnal di lembaga |
|---|---|---|---|
| Lembaga | nominal N | S = fee Pivot + biaya pindah dana (+ biaya platform bila ada) | E2 penerimaan bruto N; **E4**: beban fee S ke Dana Amil (`Donation.fee = split_amount`), clearing berkurang S. Memakai aturan E4 yang sama (ditahan bila saldo clearing AMIL kurang). |
| Donor | N + B | B (menutup fee Pivot + biaya pindah dana) | E2 penerimaan bruto N. **Tidak ada beban**: B tidak pernah masuk kas lembaga (langsung ke perusahaan lewat split), jadi tidak perlu titipan 2-1340. |

- Akun clearing Xendit/Pivot = `Lainnya` (`Donation.gateway` diisi saat metode dipilih).
- Pemicu: `Donation.mark_paid` memanggil `post_fee` bila pembayaran Pivot dan lembaga yang menanggung.
- Yang BELUM: pencatatan di sisi perusahaan (pendapatan biaya layanan, beban Pivot), settlement ke bank untuk Pivot, dan keputusan akuntan atas perlakuan fee dari Dana Amil untuk dana non-zakat/infak.

## Titik yang belum dihubungkan
- Pemicu E4 (fee): Pivot (lembaga menanggung) dan Xendit (fee nyata dari invoice lunas, `fees_paid_amount`) otomatis saat lunas. **Midtrans: belum** (API status tidak memberi fee; masuk lewat laporan settlement).
- Pemicu E5 (settlement): Desk > Donation > pilih donasi Paid (gateway Lainnya) > menu Aksi > **Catat Settlement** (`donasionline.settlement`, hanya System Manager/Accounts Manager). Belum ada impor otomatis rekening koran.
- Laporan **Rekap Split Pivot** (Desk): pokok, biaya layanan donor, split ke perusahaan, bagian yang ditanggung lembaga, neto diterima lembaga per hari, sebagai bahan pembukuan sisi perusahaan (perusahaan = entitas terpisah, tidak dibukukan di sistem ini).
- Jenis dana kampanye hasil impor = `infak_bebas` (PROVISIONAL); pengelola harus menetapkan `infak_terikat` per kampanye yang memang terikat.
- Refund (E10), penyaluran (E6), titipan (E8) belum.
- **Wakaf titipan**: dana yang diterima untuk nazhir adalah titipan (kewajiban), bukan pendapatan. Aturan jurnal penerimaan dan penerusan belum diputuskan; saat ini hanya ada pencatatan operasional (Penerusan Wakaf + laporan saldo).
- **Fee penerusan (F25)** ditahan: nilai penerusan = bruto.
- Pilihan pemilik: F1 platform = amil/penerima ZIS berizin, F7 penerimaan ke Kas/Bank (sementara). Jawaban F2–F29 lain belum ada; semua rumus tetap PROVISIONAL.
- Fidyah (F13) dan qurban (F23): belum ada aturan jurnal.
- Laporan operasional yang ada: Donasi Belum Dijurnal, Saldo Titipan Wakaf, Moderasi Doa (bukan laporan keuangan resmi).
