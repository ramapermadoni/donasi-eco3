# Sprint: Notifikasi Donor

Status: SELESAI tahap 1 dan 2 (2026-12-09); tahap 3 hanya opsional dan belum dikerjakan.
Catatan realisasi: pemicu kabar/kampanye/penyaluran/laporan (2.1-2.3) dibuat bersama tahap 1 lewat `doc_events`; pengumuman admin = DocType `Pengumuman Donor` dengan tombol kirim di Desk; teks notifikasi tersimpan dalam bahasa Indonesia (tampilan halaman dwibahasa).

## Tujuan
Donor melihat notifikasi lengkap (bukan hanya "doa diaminkan"), dengan halaman khusus dan kategori.

## Di luar cakupan (fitur masih nonaktif)
Gamifikasi dan sedekah rutin. Kategori & pemicunya ditambahkan nanti saat fiturnya dinyalakan.

## Keputusan
- Pendekatan A: notifikasi disimpan di tabel, dibuat saat kejadian.
- Kategori: `transaksi`, `kabar`, `doa` (+ `info` untuk pengumuman admin, tahap 2).
- Tiap notifikasi punya `dedup_key` unik, agar kejadian yang terulang (webhook ganda, job ulang) tidak membuat baris dobel.

## Tahap 1 — Fondasi + Transaksi + Doa
| # | Tugas | Selesai bila |
|---|-------|--------------|
| 1.1 | DocType `Notifikasi Donor` (donor, kategori, judul, isi, tautan, ref_doctype/ref_name, dedup_key unik, read_at) + indeks (donor, read_at, creation) | migrate di donasi & uji OK |
| 1.2 | Helper `notifikasi.buat(donor, kategori, judul, isi, tautan, dedup_key)` idempoten | tes: panggil 2x = 1 baris |
| 1.3 | Pemicu Transaksi: donasi dibuat belum dibayar; bayar sukses; gagal/kedaluwarsa (di titik status donasi berubah, termasuk webhook) | tes tiap status membuat tepat 1 notif |
| 1.4 | Migrasi doa-amin: `Doa Amin` tetap sumber, notif doa dibuat/digabung per doa (tidak spam per amin) | tes: 5 amin = 1 notif, total terupdate |
| 1.5 | API: `list_notifications(kategori, cursor)`, `unread_count`, `mark_read(id|semua)`; tetap kompatibel dengan lonceng lama | tes API + katalog `api/catalog.py` diperbarui |
| 1.6 | UI lonceng: 5 terbaru, badge dari `unread_count`, tautan "Lihat semua" | cek di headless Chrome |
| 1.7 | Halaman `/notifikasi`: tab Semua/Transaksi/Kabar/Doa, titik belum dibaca, "Tandai semua dibaca", klik → tujuan, pagination "muat lebih", state kosong, id+en | cek di headless Chrome |
| 1.8 | Notif "belum bayar" punya aksi "Lanjutkan pembayaran" | klik membuka halaman bayar donasi tsb |
| 1.9 | Retensi: notifikasi terbaca > 90 hari dibersihkan job terjadwal | tes job |
| 1.10 | Dokumentasi (`docs/sistem/09-katalog-api-ui.md`), tes penuh, commit, push ke 2 repo | semua tes hijau |

## Tahap 2 — Kabar, Kampanye, Laporan
| # | Tugas | Selesai bila |
|---|-------|--------------|
| 2.1 | Pemicu: Penyaluran/Laporan baru → donor program terkait (job latar, batch) | tes fan-out hanya ke donor relevan |
| 2.2 | Pemicu: kabar/artikel baru → semua donor (job latar, batch, tanpa bikin transaksi lambat) | tes + ukur waktu |
| 2.3 | Pemicu: kampanye baru aktif → semua donor | tes |
| 2.4 | Pemicu: program yang pernah didonasi hampir (90%) / mencapai target | tes sekali per ambang |
| 2.5 | Notifikasi pengumuman admin (kategori `info`) dari Desk | tes |
| 2.6 | Pengingat sebelum donasi belum-bayar kedaluwarsa | tes |

## Tahap 3 — Opsional (pilih nanti)
- Pengaturan notifikasi per kategori di /akun (donor bisa mematikan).
- Kirim WhatsApp/email untuk kategori penting.
- Setelah fitur dinyalakan: notif gamifikasi, pengingat sedekah rutin.

## Risiko
- Fan-out ke semua donor bisa berat → wajib job latar + batch.
- Notif dobel dari webhook berulang → ditangani `dedup_key`.
- Isi notifikasi memuat nama/nominal → hanya tampil ke donor pemiliknya (cek akses di API).
