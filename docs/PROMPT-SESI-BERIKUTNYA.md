# Prompt untuk sesi pengerjaan berikutnya

Tempelkan teks di dalam blok berikut sebagai pesan pertama sesi Claude Code baru (dari folder `/Users/ramapermadoni/Project/docker/donasi-eco3`).
Ganti `<TUGAS>` dengan butir yang ingin dikerjakan (lihat daftar di bawah blok). Untuk sesi khusus pengujian pakai [PROMPT-SESI-QC.md](PROMPT-SESI-QC.md).

```
Kita melanjutkan proyek donasi-eco3 (Frappe 16 + ERPNext di Docker, app `donasionline`, UI Vue di ui/). Bahasa kerja Indonesia, jawaban ringkas dan jujur.

Baca dulu, berurutan: WORK-ORDER.md, docs/SPRINT.md (tabel Kemajuan dan "Pengingat penutupan"), docs/HANDOVER-QC.md (keadaan terkini dan peta yang sudah/belum terbukti), docs/sistem/08-celah-asumsi-dan-risiko.md, docs/sistem/09-katalog-api-ui.md, docs/KEPUTUSAN.md. Jangan membaca atau mem-push docs/lpm/.

Keadaan: DocType, API, dan UI sudah dibangun dan teruji (105 tes lulus di uji.localhost). Tugas kita menutup sisa pekerjaan di docs/SPRINT.md, bukan membangun ulang.

Kerjakan: <TUGAS>.

Aturan:
- Mulai dengan memastikan stack jalan di http://localhost:8082 (Desk di /desk) dan seluruh tes lulus (bench --site uji.localhost run-tests --app donasionline; makan 1-2 menit, jalankan di latar belakang bila perlu). Laporkan hasilnya sebelum mengubah apa pun.
- Untuk tugas bertanda "Butuh pemilik", tanyakan saya dulu; jangan menebak keputusan, kunci, atau kebijakan. Jangan minta ulang kunci integrasi (Midtrans, Turnstile, WhatsApp sudah terpasang; lokasinya di docs/HANDOVER-QC.md bagian 4).
- Per tugas: rencana singkat, ubah, tes, bangun ulang UI bila perlu (cd ui && npm run build:gabung), restart layanan yang relevan, commit dan push (izin tetap saya berikan untuk setiap perubahan), lalu laporan dengan bukti perintah.
- Perubahan hooks.py: clear-cache lalu restart backend dan worker. Perubahan UI: Cmd+Shift+R di peramban saya; gambar yang berubah sebaiknya diganti namanya (cache 1 jam).
- Rahasia (token GitHub, Server Key Midtrans, kunci WA, secret Turnstile, cookie/sid) tidak boleh ditulis ke berkas, git, memori, atau keluaran. Jangan minta saya menempel cookie atau curl berisi sesi. Pindai rahasia sebelum push (tools/pindai_rahasia.sh). Jangan commit .env, docs/lpm/, _draft/, iz.py (git add -A -- . ':(exclude)_draft' ':(exclude)iz.py'). Token GitHub: minta saya bila belum ada di sesi; pakai sekali, jangan simpan.
- Tindakan merusak data (hapus kampanye/donasi, reset DB, hapus volume) hanya setelah persetujuan saya dan cadangan.
- Kirim WhatsApp hanya ke nomor yang saya sebut. Aturan akuntansi tetap PROVISIONAL; jangan mengaktifkan posting_enabled.
- Setiap method API baru: catat di docs/sistem/09 (tools/cek_katalog_api.py harus bersih), tambahkan tes, dan bila dipanggil UI tambahkan rutenya di ui/src/apiShim.js.
- Jangan klaim selesai tanpa menjalankan pembuktinya; sebutkan apa yang belum terbukti. Akhiri dengan memperbarui docs/sistem/08 dan 09 bila ada perubahan, dan centang kemajuan di docs/SPRINT.md serta tabel di docs/HANDOVER-QC.md.
- Saat saya menyatakan semua sprint selesai, INGATKAN: jurnal akuntansi belum dibuat untuk donasi lunas karena posting_enabled = 0 (sebutkan jumlah donasi Paid yang belum dijurnal).

Mulai dengan ringkasan keadaan (maksimal 10 baris) dan usulan urutan langkah untuk tugas di atas, lalu tunggu persetujuan saya.
```

## Pilihan `<TUGAS>`

| Butir | Isi | Syarat |
|---|---|---|
| Webhook Midtrans (SPRINT 2.3) | Notifikasi pembayaran masuk lewat URL publik (terowongan stabil atau domain); donasi lunas tanpa polling | **Butuh pemilik**: URL publik sementara dan mendaftarkannya di dasbor Midtrans |
| Uji produksi QRIS/GoPay (2.2) | Nominal kecil di produksi (sandbox akun ini tidak mengaktifkannya) | Kunci produksi dari pemilik |
| Konten asli (4.5) | Kampanye, mitra/nazhir, penyaluran, artikel; halaman Legal ditinjau penasihat hukum | **Butuh pemilik**: bahan konten dan tinjauan hukum |
| Qurban (4.2) | Dibuka atau tetap ditunda | Keputusan pemilik (saat ini: nanti) |
| Akuntansi (Sprint 6, F2-F29) | Aturan jurnal disahkan lalu posting diaktifkan | Persetujuan akuntan/ahli syariah |
| Rapikan Beranda kosong | Tampilan ramah saat belum ada kampanye | Boleh langsung |
| Blokir pengguna komentar video | "Sembunyikan pengguna ini" (teks sudah ada di i18n) | Boleh langsung; kebijakan dulu |
| Saklar fitur tambahan | Tambah centang lain di Pengaturan Fitur | Sebutkan fitur yang mau diberi saklar |
| Perbaikan temuan QC | Cacat dari `docs/QC-LAPORAN-<tanggal>.md` | Setelah sesi QC |
