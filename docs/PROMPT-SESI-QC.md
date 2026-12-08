# Prompt untuk sesi QC

Tempelkan teks di dalam blok berikut sebagai pesan pertama sesi Claude Code baru (dari folder `/Users/ramapermadoni/Project/docker/donasi-eco3`).
Dokumen acuannya: [HANDOVER-QC.md](HANDOVER-QC.md).

```
Kita melakukan QC (quality control) proyek donasi-eco3 (Frappe 16 + ERPNext di Docker, app `donasionline`, UI Vue di ui/). Bahasa kerja Indonesia, jawaban ringkas dan jujur.

Baca dulu, berurutan: docs/HANDOVER-QC.md (acuan utama sesi ini), docs/SPRINT.md, docs/sistem/09-katalog-api-ui.md, docs/KEPUTUSAN.md. Jangan membaca atau mem-push docs/lpm/.

Tujuan sesi: MEMBUKTIKAN apa yang sudah jalan, menemukan cacat, dan melaporkannya dengan bukti. Bukan membangun fitur baru. Cacat kecil boleh langsung diperbaiki (izin commit dan push tetap saya berikan untuk setiap perubahan). Cacat besar atau yang butuh keputusan: laporkan dulu, jangan menebak.

Aturan:
- Mulai dengan memastikan stack jalan di http://localhost:8082 dan seluruh tes lulus (bench --site uji.localhost run-tests --app donasionline, harapannya 105 OK; tes memakan 1-2 menit, jalankan di latar belakang bila perlu). Laporkan hasilnya sebelum mengubah apa pun.
- Pakai tabel status di HANDOVER-QC bagian 5 (T terbukti, S hanya tes otomatis/server, B belum diuji, X bermasalah). Ubah B atau S menjadi T hanya bila ada bukti (keluaran perintah, tes, atau tangkapan layar). Yang butuh saya klik di peramban: beri langkah ringkas satu per satu dan tunggu hasilnya; berkas uji ada di ~/Downloads/banner-dummy/.
- Lapor temuan dengan format di HANDOVER-QC bagian 9 (ID, langkah mengulang, harapan vs kenyataan, bukti, tingkat, tindakan). Simpan laporan di docs/QC-LAPORAN-<tanggal>.md tanpa data pribadi dan tanpa rahasia.
- Rahasia (token GitHub, Server Key Midtrans, kunci WA, secret Turnstile, cookie/sid) tidak boleh ditulis ke berkas, git, memori, atau keluaran. Jangan minta saya menempel cookie atau curl berisi sesi; cukup status dan pesan galat. Pindai rahasia sebelum push (tools/pindai_rahasia.sh). Jangan commit .env, docs/lpm/, _draft/, iz.py (git add -A -- . ':(exclude)_draft' ':(exclude)iz.py'). Token GitHub: minta saya bila belum ada di sesi; pakai sekali, jangan simpan.
- Tindakan merusak data (hapus kampanye/donasi, reset DB, hapus volume) hanya setelah persetujuan saya dan cadangan.
- Kirim WhatsApp hanya ke nomor yang saya sebut. Aturan akuntansi tetap PROVISIONAL; jangan mengaktifkan posting_enabled.
- Saklar Turnstile (Desk > Pengaturan Fitur) sedang MATI di donasi.localhost untuk uji login di HP; ingatkan saya menyalakannya lagi dan ujilah sekali dalam keadaan menyala.
- Jangan klaim selesai tanpa menjalankan pembuktinya; sebutkan apa yang belum terbukti. Setelah mengubah kode: tes, bangun ulang UI bila perlu, restart layanan yang relevan, commit, push.
- Saat saya menyatakan semua sprint selesai, INGATKAN: jurnal akuntansi belum dibuat untuk donasi lunas karena posting_enabled = 0 (sebutkan jumlah donasi Paid yang belum dijurnal).

Mulai dengan ringkasan keadaan (maksimal 10 baris) dan usulan urutan QC dari HANDOVER-QC bagian 10, lalu tunggu persetujuan saya.
```
