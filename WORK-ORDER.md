# WORK ORDER: donasi-eco3 (sesi berikutnya)

Dibuat 2026-11-30. Menggantikan work order 2026-11-22 (diarsipkan di `docs/arsip/WORK-ORDER-2026-11-22.md`; fase W0–W8 di sana sudah lewat). Bahasa kerja: Indonesia. Pemilik proyek menyukai: rencana singkat dulu, eksekusi bertahap, laporan jujur (terbukti vs belum), jawaban ringkas.

## 1. Keadaan proyek (FAKTA per 2026-11-30, HEAD main)
- Stack: Frappe 16 + ERPNext 16 di Docker, project `donasi-eco3`, port **8082**, site `donasi.localhost` (utama) dan `uji.localhost` (tes). App kustom `donasionline` di `apps/donasionline`. UI Vue di `ui/` (mode gabung: `npm run build:gabung` → `apps/donasionline/donasionline/public/ui`).
- **Sudah dibangun**: ±37 DocType, ±70 method API, UI tersambung lewat `ui/src/apiShim.js`, Midtrans sandbox (Core/Snap, webhook, polling), wakaf dua mode + Penerusan Wakaf, konten contoh + pembersih, doa dari server + moderasi, hapus akun + avatar, 60 tes (`bench --site uji.localhost run-tests --app donasionline`).
- Dokumen: `docs/sistem/00..09` (09 = katalog API, berlaku), `docs/KEPUTUSAN.md`, `docs/KONTEN-CONTOH.md`, `docs/SPRINT.md` (backlog sprint ini).
- Belum: lihat `docs/sistem/08-celah-asumsi-dan-risiko.md` dan `docs/SPRINT.md`.

## 2. Aturan keras
1. Kerja hanya di folder ini. Jangan sentuh stack Docker lain atau hapus container/volume bukan milik `donasi-eco3`. Jangan restart Docker Desktop tanpa izin. Volume lama `sedekah-erp_*`: hapus hanya atas izin.
2. Dilarang menulis ke sedekah.id nyata. `docs/lpm/` hanya baca dan tidak boleh di-push (repo GitHub publik).
3. **Rahasia**: token GitHub, Server Key Midtrans, kunci WA tidak boleh ditulis ke berkas, git, memori, log, atau keluaran. Token GitHub dipakai hanya inline di perintah push (ambil dari pengguna/transkrip, jangan dicetak). Pindai pola token GitHub dan kunci server Midtrans sebelum tiap push. Jangan commit `.env`, `docs/lpm/`, `_draft/`, `iz.py`.
4. Izin tetap pemilik: commit dan push setiap perubahan ke `ramapermadoni/donasi-eco3` branch main (`git add -A -- . ':(exclude)_draft' ':(exclude)iz.py'`; akhiri pesan commit dengan baris Co-Authored-By dari sistem). Perintah destruktif pada data (pembersihan konten contoh, hapus volume, reset DB) wajib persetujuan dan cadangan dulu.
5. Aturan akuntansi PROVISIONAL (`posting_enabled=0`) sampai akuntan menjawab F1–F29. Jangan mengaktifkan posting atau mengarang keputusan akuntansi.
6. Jangan klaim "selesai/lulus" tanpa menjalankan perintah pembuktinya; laporkan celah apa adanya, tandai FAKTA/USULAN/ASUMSI.
7. Tulis tes untuk setiap perilaku baru. Jalankan seluruh tes sebelum commit. Jangan jalankan fungsi yang me-commit (mis. `import_snapshot.run()`) di `uji.localhost` dari dalam tes.

## 3. Pelajaran teknis
- Setelah backend restart: `docker compose restart frontend` agar tidak 502. Docker mati: `open -a Docker` lalu `docker compose up -d`.
- Backend dev memakai bind mount app; perubahan Python butuh restart backend untuk dibaca. Perubahan UI: `npm run build:gabung` di `ui/`.
- `bench --site X execute ...`, `bench console < file.py`. macOS: `sed -i ''`.
- Gunicorn: `/home/frappe/frappe-bench/env/bin/gunicorn --chdir=/home/frappe/frappe-bench/sites ...` (lihat arsip work order bagian 3 untuk perintah lengkap).
- Frappe: method tamu butuh `allow_guest=True`, tulis butuh CSRF; GET tidak otomatis commit (commit manual bila menulis).
- Konten dari server hanya menimpa UI setelah `konten_contoh_dibersihkan`; sebelum itu UI tetap statis.
- Jangan simpan kode OTP di log; `donasionline_otp_dev_echo` hanya untuk dev.
- Midtrans sandbox: Notification URL butuh URL publik; bila tak ada, pelunasan lewat polling `donation.status`.

## 4. Pekerjaan sesi ini
Ambil dari `docs/SPRINT.md`, mulai **Sprint 1** kecuali pemilik menunjuk lain. Urutan awal:
1. Konfirmasi ke pemilik: sprint mana, dan jawaban item "Butuh pemilik" yang relevan (jangan menebak).
2. Per tugas: rencana satu-dua kalimat → ubah → tes → commit+push → laporan singkat dengan bukti.
3. Sebelum menutup sesi: perbarui bagian terkait di `docs/sistem/` (terutama 08 dan 09 bila API/DocType berubah) dan centang kemajuan di `docs/SPRINT.md`.
4. Standing instruction lama: ringkasan ke WhatsApp hanya bila pemilik memberi kunci API WA yang berlaku; bila tidak, ringkasan di chat saja.

## 5. Selesai bila
Setiap tugas sprint yang dikerjakan memenuhi kolom "Selesai bila" di `docs/SPRINT.md`, tes seluruhnya lulus, perubahan ter-push, dan celah yang tersisa dicatat jujur di dokumen 08.
