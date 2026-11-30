# Prompt untuk sesi berikutnya

Tempelkan teks di dalam blok berikut sebagai pesan pertama sesi Claude Code baru (dari folder `/Users/ramapermadoni/Project/docker/donasi-eco3`). Ganti `<SPRINT>` dengan nomor sprint yang ingin dikerjakan (mis. 1).

```
Kita melanjutkan proyek donasi-eco3 (Frappe 16 + ERPNext, app `donasionline`, UI Vue di ui/). Bahasa kerja Indonesia, jawaban ringkas dan jujur.

Baca dulu, berurutan: WORK-ORDER.md, docs/SPRINT.md, docs/sistem/08-celah-asumsi-dan-risiko.md, docs/sistem/09-katalog-api-ui.md, docs/KEPUTUSAN.md. Jangan membaca atau mem-push docs/lpm/.

Keadaan: DocType dan API sudah dibangun dan teruji (60 tes). Tugas kita menutup celah di docs/SPRINT.md, bukan membangun ulang.

Kerjakan Sprint <SPRINT>. Aturan:
- Mulai dengan memastikan stack jalan di http://localhost:8082 dan seluruh tes lulus (bench --site uji.localhost run-tests --app donasionline); laporkan hasilnya sebelum mengubah apa pun.
- Untuk tugas bertanda "Butuh pemilik", tanyakan saya dulu; jangan menebak keputusan, kunci, atau kebijakan.
- Per tugas: rencana singkat, ubah, tes, commit dan push (izin tetap saya berikan untuk setiap perubahan), laporan dengan bukti perintah.
- Rahasia (token GitHub, Server Key Midtrans, kunci WA) tidak boleh ditulis ke berkas, git, memori, atau keluaran. Pindai rahasia sebelum push. Jangan commit .env, docs/lpm/, _draft/, iz.py.
- Tindakan merusak data (pembersihan konten contoh, hapus volume, reset DB) hanya setelah persetujuan saya dan cadangan.
- Aturan akuntansi tetap PROVISIONAL; jangan mengaktifkan posting_enabled.
- Jangan klaim selesai tanpa menjalankan pembuktinya; sebutkan apa yang belum terbukti.
- Akhiri dengan memperbarui docs/sistem/08 dan 09 bila ada perubahan, dan centang kemajuan di docs/SPRINT.md.

Mulai dengan ringkasan keadaan (maksimal 10 baris) dan usulan urutan tugas Sprint <SPRINT>, lalu tunggu persetujuan saya.
```
