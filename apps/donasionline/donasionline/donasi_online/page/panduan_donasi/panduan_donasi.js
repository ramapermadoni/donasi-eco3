// Panduan pengelolaan sistem donasi online (halaman Desk). Isi statis, tanpa panggilan server.
(function () {
// ===== ISI PANDUAN =====
// Blok: ['p', html] ['ul', [html]] ['steps', [html]] ['tip'|'warn'|'info', html] ['table', [kepala], [[sel]]] ['go', [[label, rute]]]
// rute: "List|Doctype" | "Form|Doctype" | "Report|Nama" | "Page|nama-halaman"
const MODUL = [
	{
		id: "mulai", ikon: "rocket", judul: "Mulai Cepat", warna: "#005399",
		ringkas: "Peta sistem, checklist hari pertama, dan istilah penting.",
		topik: [
			{
				id: "peta", judul: "Peta singkat sistem", tags: "gambaran umum arsitektur situs desk peran role",
				isi: [
					["p", "Sistem ini punya <b>dua sisi</b>: <b>situs donatur</b> (alamat <code>/donasi</code>, tempat orang berdonasi) dan <b>Desk</b> (tempat kamu mengelola, yang sedang kamu buka sekarang). Semua yang tampil di situs donatur dikelola dari Desk."],
					["table", ["Sisi", "Fungsi", "Siapa"], [
						["Situs donatur", "Beranda, daftar program, detail kampanye, form donasi, riwayat, akun, zakat, wakaf, sedekah rutin, Jalan Kebaikan", "Donatur (login lewat OTP WhatsApp)"],
						["Desk", "Kelola konten, donasi, pembayaran, jurnal akuntansi, pengaturan", "Petugas lembaga"],
					]],
					["p", "Peran petugas di Desk:"],
					["table", ["Peran", "Boleh apa"], [
						["Petugas Donasi", "Konten situs, donatur, moderasi doa, metode pembayaran, gamifikasi, rutin"],
						["Akuntan Donasi", "Penerusan wakaf dan hal pembukuan"],
						["Accounts Manager", "Kampanye, donasi, Dana, jurnal dan settlement"],
						["System Manager", "Semuanya, termasuk Pengaturan dan kunci integrasi"],
					]],
					["tip", "Menu di sebelah kiri dikelompokkan: Donasi, Konten Situs, Interaksi Donatur, Keuangan, Sedekah Rutin &amp; Gamifikasi, Laporan, Pengaturan. Panduan ini mengikuti pengelompokan yang sama."],
				],
			},
			{
				id: "checklist", judul: "Checklist hari pertama (go-live)", tags: "instal produksi persiapan awal live kunci pembayaran",
				isi: [
					["p", "Centang yang sudah selesai. Centangan tersimpan di peramban ini."],
					["cek", "golive", [
						"Instal aplikasi dan <code>migrate</code> berhasil, situs terbuka di HTTPS",
						"Pengaturan Donasi: <b>Perusahaan</b>, <b>Peran Platform</b>, <b>Cost Center Operasional Amil</b> terisi",
						"Pengaturan Donasi: identitas lembaga (nama, email) dan halaman legal diperiksa",
						"Pilih <b>Penyedia pembayaran</b> dan isi kunci (Pivot / Xendit / Midtrans)",
						"Pivot: <b>lingkungan</b> sesuai kunci, <b>Split Merchant ID</b> terisi, tarif sesuai kesepakatan",
						"Webhook didaftarkan di dashboard penyedia (Xendit, Midtrans)",
						"Metode Pembayaran: yang tidak dipakai dinonaktifkan; batas min/maks diperiksa",
						"Satu <b>donasi percobaan nominal kecil</b> sampai lunas dan statusnya benar",
						"Kanal OTP/WhatsApp dites: donatur bisa daftar dan masuk",
						"Turnstile dinyalakan dan kuncinya terisi (sebelum situs dibuka publik)",
						"Konten diisi: banner 16:9, program, artikel, mitra, penyaluran",
						"Konten contoh <b>tidak</b> terpasang (atau sudah dibersihkan)",
						"Posting jurnal: diputuskan menyala atau tidak (aturan masih PROVISIONAL)",
						"Kunci/token yang pernah terkirim lewat chat sudah dirotasi",
					]],
					["warn", "Pembayaran lewat kunci <b>Production</b> memakai uang sungguhan. Lakukan percobaan dengan nominal terkecil yang diizinkan dan bayar sendiri."],
					["go", [["Buka Pengaturan Donasi", "Form|Pengaturan Donasi"], ["Buka Pengaturan Fitur", "Form|Pengaturan Fitur"]]],
				],
			},
			{
				id: "istilah", judul: "Istilah penting", tags: "glosarium kamus arti program dana clearing split fee hak amil settlement e2 e3 e4 e5",
				isi: [
					["table", ["Istilah", "Artinya di sistem ini"], [
						["Kampanye", "Halaman penggalangan yang dilihat donatur. Menentukan jenis dana dan program."],
						["Program (Cost Center)", "Pos akuntansi tempat donasi dicatat. Setiap donasi wajib punya program."],
						["Jenis dana", "zakat, infak bebas, infak terikat, wakaf, fidyah, qurban. Menentukan akun dan Dana pembukuannya."],
						["Dana", "Kantong pembukuan: ZAKAT, INFAK-TT (tanpa pembatasan), INFAK-T (terikat), AMIL."],
						["Hak amil", "Bagian untuk amil dari donasi, dihitung dengan persen di Pengaturan Donasi."],
						["Clearing", "Akun penampung uang yang masih di penyedia pembayaran, sebelum cair ke bank."],
						["Settlement", "Pencairan dari penyedia ke bank. Dicatat di sistem lewat menu Catat Settlement."],
						["Fee", "Biaya transaksi penyedia pembayaran."],
						["Split", "Pembagian pembayaran Pivot: sebagian langsung ke akun perusahaan, sisanya ke lembaga."],
						["Jurnal E2 / E3 / E4 / E5", "E2 penerimaan, E3 hak amil, E4 fee, E5 settlement."],
						["Paid / Pending", "Donasi sudah lunas / masih menunggu pembayaran."],
						["PROVISIONAL", "Aturan jurnal yang belum disahkan akuntan. Boleh dipakai, tapi harus diperiksa sebelum dijadikan acuan resmi."],
					]],
				],
			},
		],
	},
	{
		id: "alur", ikon: "compass", judul: "Cara Kerja Donasi", warna: "#0f766e",
		ringkas: "Perjalanan satu donasi dari donatur sampai jurnal, dan arti setiap status.",
		topik: [
			{
				id: "perjalanan", judul: "Perjalanan sebuah donasi", tags: "alur proses pending paid pembayaran webhook jurnal langkah",
				isi: [
					["steps", [
						"Donatur memilih program, mengisi nominal, nama, dan nomor WhatsApp di form donasi.",
						"Sistem membuat <b>Donasi berstatus Pending</b> (kedaluwarsa 24 jam).",
						"Donatur memilih metode bayar. Sistem membuat <b>Permintaan Pembayaran</b> ke penyedia dan menampilkan QR, nomor VA, atau halaman bayar.",
						"Donatur membayar. Status diketahui dari <b>webhook</b> penyedia (Midtrans, Xendit) atau dari <b>pengecekan berkala</b> saat halaman donasi dibuka (semua penyedia; Pivot hanya ini).",
						"Donasi berubah jadi <b>Paid</b>. Total donatur, mitra, dan progres kampanye ikut ter-update.",
						"Bila posting jurnal menyala dan gerbang lulus: jurnal <b>E2 penerimaan</b>, <b>E3 hak amil</b>, dan <b>E4 fee</b> (bila ada) terbentuk otomatis.",
						"Saat uang cair ke bank, petugas mencatat <b>settlement (E5)</b>.",
					]],
					["info", "Donasi Paid selalu tercatat, walau jurnalnya belum terbentuk (mis. dana wakaf, fidyah, qurban atau posting dimatikan). Yang belum dijurnal terlihat di laporan <b>Donasi Belum Dijurnal</b>."],
					["go", [["Daftar Donasi", "List|Donation"], ["Donasi Belum Dijurnal", "Report|Donasi Belum Dijurnal"]]],
				],
			},
			{
				id: "status", judul: "Arti status donasi dan pembayaran", tags: "status pending paid failed expired refunded kedaluwarsa gagal",
				isi: [
					["table", ["Status", "Artinya", "Bisa berubah ke"], [
						["Pending", "Menunggu pembayaran", "Paid, Failed, Expired"],
						["Paid", "Lunas. Final", "Refunded (belum tersedia)"],
						["Failed", "Ditolak/dibatalkan penyedia", "-"],
						["Expired", "Lewat batas waktu (24 jam) atau kedaluwarsa di penyedia", "-"],
					]],
					["p", "Status hanya boleh <b>maju</b>. Pembayaran yang sudah Paid tidak mundur, dan notifikasi ganda dari penyedia diabaikan dengan aman."],
					["warn", "Jangan mengubah status donasi dengan tangan di form. Status ikut dari pembayaran. Mengubah manual membuat jurnal dan laporan tidak cocok."],
				],
			},
			{
				id: "gerbang", judul: "Kenapa donasi Paid tapi belum ada jurnal", tags: "gerbang jurnal belum dijurnal posting diblokir wakaf fidyah qurban",
				isi: [
					["p", "Jurnal otomatis hanya terbentuk bila semua syarat ini terpenuhi:"],
					["ul", [
						"<b>Aktifkan posting jurnal otomatis</b> menyala di Pengaturan Donasi",
						"Peran Platform berawalan <b>A</b> (amil/PUB berizin)",
						"Jenis dana bukan <b>wakaf, fidyah, qurban</b> (masih diblokir sampai ada keputusan pembukuan)",
						"Donasi punya <b>Program</b> (Cost Center); infak terikat wajib punya kampanye",
						"Jumlah donasi lebih dari 0",
					]],
					["tip", "Laporan <b>Donasi Belum Dijurnal</b> menampilkan semua donasi Paid yang belum punya jurnal beserta alasannya. Setelah syarat dipenuhi, jurnal bisa diposting menyusul."],
				],
			},
		],
	},
	{
		id: "donasi", ikon: "heart", judul: "Donasi & Donatur", warna: "#b45309",
		ringkas: "Memantau donasi, memeriksa pembayaran, dan mengelola data donatur.",
		topik: [
			{
				id: "kelola-donasi", judul: "Mengelola daftar donasi", tags: "donation donasi filter cari daftar tombol simulasi lunas",
				isi: [
					["steps", [
						"Buka <b>Donasi</b> di menu kiri. Gunakan filter status, kampanye, atau tanggal.",
						"Lencana warna: oranye Pending, hijau Paid, merah Failed, abu Expired. Lencana <b>(Simulasi)</b> ungu = ditandai lunas lewat tombol simulasi, tidak ada uang masuk.",
						"Buka satu donasi untuk melihat nominal, donatur, metode, dan jurnal yang terbentuk.",
					]],
					["warn", "Tombol <b>Simulasikan Lunas</b> hanya untuk uji alur. Di lingkungan produksi (kunci Production) tombol ini ditolak."],
					["info", "Donasi anonim memakai nama \"Hamba Allah\" atau \"Donatur\". Pesan/doa donatur muncul di halaman Doa kecuali disembunyikan lewat moderasi."],
					["go", [["Daftar Donasi", "List|Donation"], ["Permintaan Pembayaran", "List|Permintaan Pembayaran"]]],
				],
			},
			{
				id: "periksa-bayar", judul: "Memeriksa pembayaran yang bermasalah", tags: "permintaan pembayaran pending tidak lunas cek status webhook order id",
				isi: [
					["p", "Buka <b>Permintaan Pembayaran</b>: satu baris per usaha bayar. Di sana terlihat penyedia (<code>gateway</code>), metode, nomor VA/QR, dan status."],
					["table", ["Gejala", "Periksa"], [
						["Donasi tetap Pending padahal donatur sudah bayar", "Status di dashboard penyedia. Xendit/Midtrans: apakah URL webhook terdaftar. Buka halaman donasi donatur: status dicek ulang ke penyedia (maks. 1x/10 detik)."],
						["Tidak ada Permintaan Pembayaran", "Donatur belum memilih metode, atau pembuatan ditolak penyedia (lihat Masalah Umum)."],
						["Jumlah tidak cocok", "Nilai yang dibayar harus sama dengan total bayar (nominal + biaya layanan bila donor menanggung)."],
					]],
				],
			},
			{
				id: "donatur", judul: "Data donatur", tags: "donor donatur akun hapus akun otp telepon profil total",
				isi: [
					["p", "Donatur dibuat otomatis saat mendaftar di situs (nomor WhatsApp + OTP). Donasi tanpa login tetap diterima sebagai tamu."],
					["ul", [
						"<b>Total donasi dan jumlah donasi</b> dihitung ulang dari donasi Paid, bukan diisi manual.",
						"Donatur bisa <b>menghapus akunnya sendiri</b> dari halaman Akun (mengetik HAPUS); data pribadi dianonimkan, riwayat donasi tetap untuk pembukuan.",
						"Nomor telepon disimpan dengan awalan 62 (tanpa 0 di depan).",
					]],
					["warn", "Jangan menghapus donatur yang punya donasi. Kalau perlu, anonimkan datanya."],
					["go", [["Daftar Donatur", "List|Donor"]]],
				],
			},
			{
				id: "mitra-ref", judul: "Mitra dan tautan referal", tags: "mitra referal ref utm atribusi afiliasi slug nazhir",
				isi: [
					["p", "<b>Mitra</b> adalah pihak yang membagikan kampanye (relawan, komunitas, atau nazhir wakaf). Tiap mitra punya <code>slug</code>. Donasi yang datang lewat tautan dengan <code>?ref=slug</code> tercatat atas mitra itu, dan total galang mitra ikut dihitung."],
					["steps", [
						"Buat Mitra: slug, nama, avatar/logo.",
						"Bagikan tautan kampanye dengan tambahan <code>?ref=slug-mitra</code>.",
						"Pantau total galang di data Mitra.",
					]],
					["info", "Untuk <b>nazhir wakaf</b>, isi <b>No. registrasi nazhir BWI</b> pada mitra. Tanpa nomor itu, kampanye wakaf mode Titipan tidak bisa menerima donasi."],
					["go", [["Daftar Mitra", "List|Mitra"]]],
				],
			},
		],
	},
	{
		id: "kampanye", ikon: "megaphone", judul: "Kampanye", warna: "#7c3aed",
		ringkas: "Membuat dan merawat kampanye penggalangan.",
		topik: [
			{
				id: "buat-kampanye", judul: "Membuat kampanye baru", tags: "kampanye program tambah baru buat gambar kategori jenis dana status draft aktif selesai",
				isi: [
					["steps", [
						"Buka <b>Kampanye</b> lalu <b>Tambah</b>.",
						"Isi <b>Kode</b> dan <b>Nama</b> kampanye. Pilih <b>Jenis Dana</b> dengan teliti: ini menentukan jurnal dan tidak boleh diubah-ubah setelah ada donasi.",
						"Unggah <b>Gambar</b> rasio 16:9, ideal 1280 × 720 px. Di kartu beranda sisi kiri dan kanan terpotong (jadi 4:3), jadi letakkan hal penting di tengah.",
						"Pilih <b>Kategori</b> agar tampil di filter daftar kampanye (kosong: hanya muncul di \"Semua\").",
						"Pilih <b>Program (Cost Center)</b> tempat donasi dibukukan.",
						"Set <b>Status</b> ke <b>aktif</b> saat siap tayang. <b>draft</b> tidak tampil dan tidak menerima donasi.",
					]],
					["table", ["Jenis dana", "Dicatat sebagai", "Catatan"], [
						["zakat", "Dana ZAKAT", "Ada hak amil (persen zakat)"],
						["infak_bebas", "INFAK-TT (tanpa pembatasan)", "Ada hak amil (persen infak)"],
						["infak_terikat", "INFAK-T (terikat)", "Wajib punya kampanye"],
						["wakaf", "Belum dijurnal", "Ikuti gerbang wakaf; lihat modul Zakat, Wakaf &amp; Qurban"],
						["fidyah, qurban", "Belum dijurnal", "Menunggu keputusan pembukuan"],
					]],
					["go", [["Daftar Kampanye", "List|Kampanye Donasi"]]],
				],
			},
			{
				id: "kampanye-sistem", judul: "Kampanye bawaan sistem", tags: "sedekah umum zakat wakaf umum fidyah sistem jangan dihapus bawaan",
				isi: [
					["p", "Saat instal, sistem membuat kampanye bawaan: <b>Sedekah Umum</b>, <b>Zakat</b> (penghasilan, maal, emas &amp; perak, investasi, perniagaan), <b>Wakaf Umum</b>, dan <b>Fidyah</b>. Tombol Donasi Cepat, kalkulator zakat, dan halaman wakaf memakainya."],
					["warn", "Jangan menghapus atau mengganti kode kampanye bawaan. Menonaktifkan boleh, menghapus membuat tombol terkait tidak berfungsi."],
				],
			},
			{
				id: "progres", judul: "Target, progres, dan kampanye selesai", tags: "target terkumpul progres persen selesai tutup",
				isi: [
					["ul", [
						"Nominal <b>terkumpul</b> dan <b>persen</b> dihitung dari donasi Paid, bukan diisi tangan.",
						"Status <b>draft</b> atau kampanye <b>tidak aktif</b> (centang <b>Aktif</b> dicabut) menolak donasi baru. Donasi lama tetap tercatat.",
						"Status <b>selesai</b> menandai kampanye tuntas di tampilan. Untuk benar-benar menghentikan donasi baru, nonaktifkan kampanyenya.",
						"Saat donasi melewati <b>90%</b> dan <b>100%</b> target, donatur kampanye itu menerima notifikasi (sekali per ambang).",
					]],
				],
			},
			{
				id: "tampil-beranda", judul: "Mengatur tampil di beranda dan bahasa", tags: "pilihan featured home rank beranda terbaru urutan inggris english title en deskripsi slug target",
				isi: [
					["ul", [
						"<b>Is Featured</b> menandai kampanye <b>Pilihan</b> di beranda; <b>Featured Excerpt</b> adalah kalimat singkat di kartunya. <b>Home Rank</b> mengatur urutan tampil di beranda (cek hasilnya di beranda setelah mengisi).",
						"Bagian <b>Pilihan</b> menampilkan hingga 20 kampanye dan <b>Terbaru</b> hingga 8; selebihnya ada di halaman Program.",
						"<b>Slug</b> adalah bagian alamat kampanye (<code>/campaigns/slug</code>). Jangan diubah setelah dibagikan, karena tautan lama jadi mati.",
						"<b>Target</b> dalam rupiah; kosong berarti tanpa bar progres.",
						"<b>Title En</b> dan <b>Description En</b> dipakai bila donatur memilih bahasa Inggris; kosong memakai teks Indonesia.",
						"<b>Deskripsi</b> berformat HTML dan dibersihkan otomatis (skrip dibuang).",
					]],
				],
			},
			{
				id: "konten-contoh", judul: "Konten contoh (dummy)", tags: "contoh dummy demo seed bersihkan sample konten contoh",
				isi: [
					["p", "Paket data contoh (kampanye \"[Contoh] …\", donatur, donasi, banner, video) bersifat <b>opsional</b> dan <b>tidak terpasang</b> di instal baru. Dipakai untuk demo atau uji tampilan."],
					["steps", [
						"Pasang: <code>bench --site SITUS execute donasionline.setup.demo.pasang</code>",
						"Lepas: <code>bench --site SITUS execute donasionline.setup.demo.lepas</code> (hanya menghapus paket itu)",
						"Bersihkan konten bertanda contoh: <code>donasionline.setup.konten_contoh.bersihkan</code> (bawaan hanya simulasi/dry-run)",
					]],
					["info", "Bila posting jurnal menyala saat memasang data contoh, <b>Journal Entry sungguhan ikut terbentuk</b>. <code>lepas</code> tidak menghapusnya. Untuk membersihkan jurnal contoh <b>sebelum</b> <code>lepas</code>: <code>donasionline.setup.demo.bersihkan_jurnal</code> (bawaan simulasi; tambah <code>--kwargs \"{'simulasi': 0}\"</code> untuk sungguhan). Hanya jurnal dari donasi contoh yang disentuh."],
					["warn", "Jangan memasang data contoh di server produksi."],
				],
			},
		],
	},
	{
		id: "konten", ikon: "newspaper", judul: "Konten Situs", warna: "#0f766e",
		ringkas: "Banner, artikel, video, penyaluran, laporan, mitra, halaman legal.",
		topik: [
			{
				id: "banner", judul: "Banner beranda", tags: "banner carousel slider gambar beranda promosi",
				isi: [
					["p", "Banner adalah gambar geser di bagian atas beranda. Field: <b>Gambar</b>, <b>Tautan</b> (ke mana saat diklik), <b>Alt</b> (deskripsi gambar), <b>Sort Order</b>, dan <b>Enabled</b>."],
					["ul", ["Matikan <b>Enabled</b> untuk menyembunyikan tanpa menghapus.", "<b>Sort Order</b> mengatur urutan geser.", "Pakai tautan relatif untuk halaman sendiri, mis. <code>/campaigns/slug-kampanye</code>."]],
					["tip", "Banner yang tampil sebagai donasi \"jejak kebaikan\" diatur terpisah di Pengaturan Fitur."],
					["go", [["Daftar Banner", "List|Banner"], ["Banner baru", "Form|Banner"]]],
				],
			},
			{
				id: "artikel", judul: "Artikel", tags: "artikel berita blog kajian tulisan kategori slug",
				isi: [
					["p", "Artikel tampil di halaman artikel situs. Isi <b>Judul</b>, <b>Slug</b> (bagian alamat, huruf kecil dan tanda hubung), <b>Excerpt</b> (ringkasan), <b>Kategori</b>, <b>Gambar</b>, <b>Tanggal</b>, <b>Penulis</b>, dan <b>Isi</b> (HTML; disanitasi otomatis, jadi skrip berbahaya dibuang)."],
					["p", "<b>Slug terkait</b> (satu per baris) menautkan artikel lain yang ditampilkan sebagai bacaan terkait."],
					["go", [["Daftar Artikel", "List|Artikel"], ["Artikel baru", "Form|Artikel"]]],
				],
			},
			{
				id: "video", judul: "Video donasi", tags: "video mp4 poster ffmpeg reels like komentar caption",
				isi: [
					["p", "Video pendek yang bisa dilihat donatur, lengkap dengan like dan komentar. Isi <b>Berkas video (mp4) atau URL</b>, <b>Poster</b> (gambar sampul), <b>Caption</b>, dan opsional <b>Kampanye</b> agar video menaut ke program itu."],
					["info", "Video unggahan (MP4/MOV/M4V/AVI/MKV) otomatis dikonversi ke WebM (lebar maks 1280 px) di antrean latar memakai <code>ffmpeg</code>, jadi butuh beberapa saat sebelum bisa diputar."],
					["warn", "Bila server tidak punya <code>ffmpeg</code>, video <b>tidak</b> dikonversi dan mungkin tak bisa diputar di semua peramban. Pastikan ffmpeg terpasang dan worker antrean <i>long</i> berjalan."],
					["info", "Like dan jumlah komentar dihitung sistem; jangan diisi manual. Komentar tidak pantas disembunyikan lewat topik <b>Moderasi komentar &amp; doa</b>."],
					["go", [["Daftar Video", "List|Video Donasi"]]],
				],
			},
			{
				id: "penyaluran", judul: "Penyaluran &amp; laporan", tags: "penyaluran laporan transparansi dokumentasi lokasi program laporan donasi",
				isi: [
					["p", "<b>Penyaluran</b> adalah berita dokumentasi pemakaian dana (judul, tanggal, lokasi, program, gambar, deskripsi, dan kampanye terkait). Ini bahan kepercayaan donatur, jadi rutin diisi."],
					["p", "<b>Laporan Donasi</b> punya <b>URL Laporan</b> (tombol Laporan), <b>Periode</b> (tanggal berapa pun di bulan laporan), dan <b>URL Donatur</b> (opsional)."],
					["ul", ["Isi <b>Periode</b> dan kosongkan URL Donatur: tombol <b>List Donatur</b> menampilkan donatur bulan itu (nama disamarkan) dalam bottom sheet.", "Isi <b>URL Donatur</b>: tombol membuka tautan itu (mis. Google Sheet).", "Kosong keduanya: tombol List Donatur tidak tampil."]],
					["go", [["Penyaluran", "List|Penyaluran"], ["Laporan Donasi", "List|Laporan Donasi"]]],
				],
			},
			{
				id: "mitra", judul: "Mitra &amp; nazhir", tags: "mitra lembaga nazhir bwi verifikasi logo registrasi",
				isi: [
					["p", "Mitra adalah lembaga atau penggalang yang tampil di situs. Field penting: <b>Nama Mitra</b>, <b>Tipe</b>, <b>Logo</b>, <b>Terverifikasi</b>, dan <b>No. registrasi nazhir BWI</b>."],
					["warn", "Untuk wakaf, mitra yang dituju di <b>Penerusan Wakaf</b> perlu data nazhir yang benar (lihat modul Zakat, Wakaf &amp; Qurban)."],
					["go", [["Daftar Mitra", "List|Mitra"]]],
				],
			},
			{
				id: "legal", judul: "Syarat &amp; Privasi (halaman legal)", tags: "legal syarat ketentuan privasi kebijakan bahasa en id kontak lembaga",
				isi: [
					["p", "Halaman <b>Syarat</b> dan <b>Privasi</b> tersedia dalam dua bahasa (satu dokumen per slug per bahasa). Isi bawaan sudah terpasang saat instal."],
					["steps", [
						"Isi dulu <b>Nama lembaga</b> dan <b>Email kontak/privasi</b> di Pengaturan Donasi, bagian identitas penyelenggara.",
						"Buka Halaman Legal, sesuaikan isi bila perlu, lalu simpan.",
						"Cek tampilannya di situs (menu Syarat &amp; Privasi).",
					]],
					["info", "Teks bawaan adalah draf umum. Minta pihak berwenang lembaga memeriksanya sebelum dipakai resmi."],
					["go", [["Halaman Legal", "List|Halaman Legal"], ["Pengaturan Donasi", "Form|Pengaturan Donasi"]]],
				],
			},
		],
	},
	{
		id: "interaksi", ikon: "message", judul: "Interaksi Donatur", warna: "#7c3aed",
		ringkas: "Doa, komentar, notifikasi, pengumuman, survei kepuasan.",
		topik: [
			{
				id: "moderasi", judul: "Moderasi komentar &amp; doa", tags: "moderasi doa komentar sembunyikan laporan amin spam",
				isi: [
					["p", "Donatur bisa menulis doa saat berdonasi dan berkomentar di video. Petugas memantau lewat laporan <b>Moderasi Doa</b>."],
					["ul", [
						"<b>Komentar Video</b>: centang <b>Disembunyikan</b> (isi alasannya) untuk menyembunyikan. Kolom jumlah laporan menunjukkan komentar yang sering dilaporkan.",
						"<b>Doa Amin</b> mencatat siapa mengaminkan doa siapa; tidak perlu diedit.",
					]],
					["go", [["Laporan Moderasi Doa", "Report|Moderasi Doa"], ["Komentar Video", "List|Komentar Video"]]],
				],
			},
			{
				id: "notifikasi", judul: "Notifikasi &amp; pengumuman", tags: "notifikasi pengumuman kabar broadcast donor lonceng whatsapp",
				isi: [
					["p", "<b>Notifikasi Donor</b> dibuat sistem (mis. donasi berhasil, kabar kampanye mendekati target). <b>Pengumuman Donor</b> dibuat petugas: isi <b>Judul</b>, <b>Isi</b>, dan <b>Tautan tujuan</b> (path, mis. <code>/campaigns/slug</code>). Menyimpan saja <b>belum</b> mengirim; kirim lewat tombol <b>Kirim</b> di dokumen (ada konfirmasi)."],
					["warn", "Pengumuman dikirim ke <b>semua donatur yang punya akun</b>, dan hanya bisa dikirim <b>sekali</b>. Periksa judul, isi, dan tautan sebelum menekan Kirim."],
					["go", [["Pengumuman Donor", "List|Pengumuman Donor"], ["Notifikasi Donor", "List|Notifikasi Donor"]]],
				],
			},
			{
				id: "survei", judul: "Survei kepuasan", tags: "survei kepuasan rating emoji skala jawaban popup feedback",
				isi: [
					["p", "Survei muncul sebagai popup setelah donasi selesai. Atur di <b>Survei Kepuasan</b>: <b>Aktif</b>, <b>Bahasa</b>, <b>Judul</b>, <b>Gambar</b>, <b>Pertanyaan</b>, <b>Skala</b> (butir rating dengan emoji), serta apakah kolom komentar aktif."],
					["ul", ["Jawaban donatur masuk ke <b>Jawaban Survei</b> (hanya baca).", "Gunakan satu survei aktif per bahasa agar tidak tumpang tindih."]],
					["go", [["Survei Kepuasan", "List|Survei Kepuasan"], ["Jawaban Survei", "List|Jawaban Survei"]]],
				],
			},
		],
	},
	{
		id: "pembayaran", ikon: "card", judul: "Pembayaran", warna: "#b45309",
		ringkas: "Midtrans, Xendit, Pivot, siapa menanggung biaya, metode pembayaran.",
		topik: [
			{
				id: "penyedia", judul: "Memilih penyedia pembayaran", tags: "penyedia gateway midtrans xendit pivot simulator payment_gateway pilih",
				isi: [
					["p", "Pilih di <b>Pengaturan Donasi → Penyedia pembayaran</b>."],
					["table", ["Pilihan", "Artinya"], [
						["(kosong)", "Perilaku lama: Midtrans dari <code>site_config</code>, atau Simulator bila tak ada kunci"],
						["Simulator", "Pembayaran palsu untuk uji. <b>Jangan</b> dipakai di produksi"],
						["Midtrans", "Kunci di Pengaturan Donasi (bagian Midtrans); <code>site_config.json</code> boleh sebagai cadangan"],
						["Xendit", "Invoice Xendit; kunci di Pengaturan Donasi; webhook memberi tahu status (lunas dikonfirmasi ulang ke API Xendit)"],
						["Pivot", "Kunci di Pengaturan Donasi; status dicek berkala (tanpa webhook); ada pemisahan (split) ke akun perusahaan"],
					]],
					["info", "Daftar metode di form donasi otomatis mengikuti penyedia: hanya kanal yang didukung penyedia terpilih yang muncul."],
					["go", [["Pengaturan Donasi", "Form|Pengaturan Donasi"]]],
				],
			},
			{
				id: "midtrans", judul: "Midtrans", tags: "midtrans snap server key client key site_config webhook notifikasi",
				isi: [
					["p", "Isi di <b>Pengaturan Donasi → bagian Midtrans</b>: <b>Server key</b>, <b>Client key</b> (publik), dan <b>Mode produksi</b>. Server key juga boleh dari <code>site_config.json</code> (<code>midtrans_server_key</code>) sebagai cadangan; skrip bantu: <code>tools/terapkan_midtrans.sh</code>."],
					["steps", [
						"Isi kunci dan centang <b>Mode produksi</b> hanya saat memakai kunci produksi.",
						"Di dashboard Midtrans, isi <b>Payment Notification URL</b> dengan <code>https://DOMAIN/api/method/donasionline.api.payment.webhook</code> (tanda tangan SHA-512 diperiksa).",
						"Coba satu donasi kecil dan cek statusnya berubah Lunas.",
					]],
					["warn", "Biaya Midtrans yang sebenarnya belum otomatis tercatat. Rencana: input atau impor dari laporan settlement (lihat topik Fee &amp; settlement di modul Keuangan)."],
				],
			},
			{
				id: "xendit", judul: "Xendit", tags: "xendit invoice webhook callback token ewallet qris va retail kanal",
				isi: [
					["p", "Isi kunci di <b>Pengaturan Donasi → bagian Xendit</b>. Donatur diarahkan ke halaman invoice Xendit dan sistem diberi tahu lewat webhook."],
					["steps", [
						"Isi <b>Secret API key</b> (<code>xnd_development_…</code> = test, <code>xnd_production_…</code> = produksi; mode mengikuti awalan) dan <b>Callback verification token</b> (Dashboard Xendit → Settings → Developers).",
						"Di dashboard Xendit, isi URL webhook <b>Invoice</b>: <code>https://DOMAIN/api/method/donasionline.api.payment.webhook_xendit</code>.",
						"Coba satu donasi kecil lalu cek statusnya.",
					]],
					["info", "Metode yang tampil di form donasi hanya yang didukung Xendit. Fee nyata Xendit yang dilaporkan webhook dicatat otomatis di Donation."],
					["warn", "Webhook butuh alamat publik. Di komputer lokal webhook tidak sampai; status baru terbaca setelah situs ada di server publik."],
				],
			},
			{
				id: "pivot", judul: "Pivot (split ke akun perusahaan)", tags: "pivot split merchant client id secret qris va bank bca bri bsi mandiri lingkungan staging production",
				isi: [
					["p", "Pivot membuat pembayaran lalu <b>memisahkan</b> sebagian ke akun perusahaan (Split Merchant ID). Isi di <b>Pengaturan Donasi → bagian Pivot</b>."],
					["steps", [
						"Isi <b>Client ID</b> dan <b>Client Secret</b> (dari dashboard Pivot).",
						"Pilih <b>Lingkungan</b>: Staging untuk uji, Production untuk uang sungguhan.",
						"Isi <b>Split Merchant ID</b> (akun perusahaan penerima split).",
						"Tentukan <b>Bank Virtual Account yang dibuka</b>. Bank yang belum aktif di akun Pivot sebaiknya dikeluarkan agar donatur tak dapat galat.",
						"Isi bagian <b>Tarif Pivot</b> sesuai kontrak (lihat topik berikut).",
						"Simpan, lalu uji satu donasi QRIS kecil.",
					]],
					["info", "Status Pivot dicek berkala oleh sistem (tanpa webhook), jadi donasi bisa butuh sejenak sebelum berubah Lunas."],
					["warn", "Instal baru memakai lingkungan Staging secara bawaan. Ganti ke Production hanya saat siap menerima uang sungguhan."],
					["go", [["Pengaturan Donasi", "Form|Pengaturan Donasi"], ["Rekap Split Pivot", "Report|Rekap Split Pivot"]]],
				],
			},
			{
				id: "biaya", judul: "Siapa menanggung biaya &amp; tarif Pivot", tags: "biaya fee tanggung lembaga donor kelipatan margin tarif qris va money movement platform",
				isi: [
					["p", "Di <b>Biaya transaksi ditanggung oleh</b> pilih:"],
					["table", ["Pilihan", "Efek"], [
						["Lembaga", "Donatur membayar nominal donasi saja. Biaya (fee penyedia + biaya pindah dana) dipotong dari sisi lembaga lewat split."],
						["Donor", "Donatur membayar nominal + biaya layanan. Biaya dibulatkan naik ke kelipatan (<b>biaya_kelipatan</b>, bawaan 1.000)."],
					]],
					["p", "Bagian <b>Tarif Pivot</b> berisi: fee QRIS (%), fee VA umum (Rp tetap), fee VA bank khusus, bank bertarif khusus, money movement fee (%) dari nilai split, serta minimum transaksi QRIS/VA. Nilai bawaan sudah diisi dari tarif yang kita ketahui, tapi <b>cocokkan dengan kontrak/dashboard Pivot</b>."],
					["tip", "<b>Margin minimum perusahaan</b> bawaan 0 karena lembaga nirlaba: yang penting biaya Pivot dan biaya pindah dana tertutup, tidak minus."],
					["info", "Donatur juga bisa memilih menanggung biaya di form donasi bila opsi biaya pilihan diaktifkan; setelah itu dicatat di Donation (Tanggung Biaya, Biaya Layanan, Total Bayar, Split)."],
				],
			},
			{
				id: "metode", judul: "Metode Pembayaran (daftar &amp; tampilan)", tags: "metode pembayaran qris va ewallet gopay ikon urutan aktif cara bayar minimum maksimum",
				isi: [
					["p", "<b>Metode Pembayaran</b> adalah katalog metode di form donasi: kode, nama, tipe, biaya tetap/persen, minimum, maksimum, ikon, urutan, aktif, dan teks cara bayar. Isi bawaan terpasang saat instal."],
					["ul", [
						"Matikan <b>Aktif</b> untuk menyembunyikan metode.",
						"Daftar akhir yang dilihat donatur adalah <b>irisan</b> katalog ini dengan kanal yang didukung penyedia aktif. GoPay tak muncul bila penyedia tak mendukungnya, walau di katalog aktif.",
						"Nominal di luar minimum/maksimum membuat metode nonaktif (abu-abu) di form.",
					]],
					["go", [["Metode Pembayaran", "List|Metode Pembayaran"]]],
				],
			},
			{
				id: "masalah-bayar", judul: "Donasi Pending / pembayaran bermasalah", tags: "pending galat 400 bni gagal tidak lunas status cek webhook permintaan pembayaran",
				isi: [
					["table", ["Gejala", "Kemungkinan penyebab", "Tindakan"], [
						["Donasi tetap Pending", "Donatur belum membayar, atau webhook/cek berkala belum jalan", "Cek <b>Permintaan Pembayaran</b> dan status di dashboard penyedia. Midtrans/Xendit butuh webhook publik."],
						["Kanal (mis. BNI) galat 400", "Kanal belum aktif di akun penyedia", "Keluarkan kanal dari daftar Bank VA di Pengaturan Donasi, atau minta penyedia mengaktifkannya."],
						["Metode tak muncul", "Penyedia tak mendukung / dinonaktifkan di katalog", "Lihat topik Metode Pembayaran."],
						["Nominal kecil ditolak", "Di bawah minimum penyedia", "Naikkan nominal atau sesuaikan minimum."],
					]],
					["go", [["Permintaan Pembayaran", "List|Permintaan Pembayaran"], ["Donasi", "List|Donation"]]],
				],
			},
		],
	},
	{
		id: "keuangan", ikon: "ledger", judul: "Keuangan &amp; Jurnal", warna: "#be123c",
		ringkas: "Dana, jurnal otomatis, hak amil, fee, settlement, laporan.",
		topik: [
			{
				id: "dana", judul: "Dana &amp; klasifikasi", tags: "dana aset neto terikat tidak terikat psak 109 zakat infak wakaf klasifikasi jenis dana",
				isi: [
					["p", "<b>Dana</b> adalah penggolongan uang menurut asetnya (mis. zakat, infak terikat, infak tidak terikat, wakaf, dana amil). Setiap kampanye punya <b>Jenis Dana</b> yang menentukan jurnalnya."],
					["warn", "Dana bawaan terpasang saat instal. Jangan menghapus atau mengganti kode dana tanpa konsultasi akuntan; jurnal merujuk padanya."],
					["go", [["Daftar Dana", "List|Dana"]]],
				],
			},
			{
				id: "jurnal", judul: "Jurnal otomatis (E2–E5)", tags: "jurnal posting e2 e3 e4 e5 penerimaan hak amil fee settle clearing gerbang provisional akuntansi",
				isi: [
					["p", "Saat donasi Lunas dan posting aktif, sistem membentuk jurnal bertahap:"],
					["table", ["Kode", "Isi"], [
						["E2", "Penerimaan donasi: masuk ke akun penampung (clearing) per penyedia"],
						["E3", "Hak amil: bagian amil dipisahkan dari dana donatur"],
						["E4", "Fee penyedia: dibebankan ke Dana Amil bila saldo amil cukup; bila tidak, jurnal <b>Ditahan</b>"],
						["E5", "Settlement: uang dari penyedia masuk bank (menutup clearing)"],
					]],
					["p", "Akun penampung: Midtrans <code>1-1110</code>, Winpay <code>1-1120</code>, penyedia lain (Xendit/Pivot) <code>1-1130</code>."],
					["p", "<b>Gerbang</b> sebelum posting: posting harus dinyalakan di Pengaturan Donasi; peran platform A; jenis dana wakaf/fidyah/qurban saat ini diblokir; program (Cost Center) wajib terisi."],
					["warn", "<b>Aturan jurnal masih PROVISIONAL.</b> Ikuti acuan LPM, tapi minta akuntan memeriksa sebelum dipakai untuk laporan resmi. Di instal baru, posting jurnal <b>mati</b> sampai dinyalakan."],
					["go", [["Donasi Belum Dijurnal", "Report|Donasi Belum Dijurnal"], ["Pengaturan Donasi", "Form|Pengaturan Donasi"]]],
				],
			},
			{
				id: "fee", judul: "Fee &amp; Catat Settlement", tags: "fee settlement catat biaya penyedia midtrans xendit pivot beban e4 e5 impor csv",
				isi: [
					["p", "Fee ditentukan per penyedia:"],
					["ul", [
						"<b>Pivot</b>: dihitung dari Tarif Pivot; bila lembaga yang menanggung, bagian split yang ditanggung lembaga jadi beban fee (E4).",
						"<b>Xendit</b>: fee nyata dari webhook disimpan di Donation.",
						"<b>Midtrans</b>: fee nyata belum otomatis. Isi nilai fee dari laporan settlement Midtrans.",
					]],
					["p", "<b>Catat Settlement</b>: di daftar Donation, pilih donasi yang sudah cair lalu jalankan aksi <b>Catat Settlement</b> untuk membentuk jurnal E5."],
					["info", "Rencana lanjutan: input/impor CSV fee untuk Midtrans dan Xendit. Sampai itu ada, fee yang belum tersedia bisa dikosongkan dan jurnalnya menyusul."],
					["go", [["Daftar Donasi", "List|Donation"], ["Rekap Split Pivot", "Report|Rekap Split Pivot"]]],
				],
			},
			{
				id: "laporan", judul: "Laporan keuangan di Desk", tags: "laporan donasi belum dijurnal rekap split pivot saldo titipan wakaf ledger rekonsiliasi",
				isi: [
					["table", ["Laporan", "Gunanya"], [
						["Donasi Belum Dijurnal", "Donasi Lunas yang belum jadi jurnal; cek rutin tiap hari saat posting aktif"],
						["Rekap Split Pivot", "Rekap pembayaran Pivot: total, biaya layanan, split"],
						["Saldo Titipan Wakaf", "Dana wakaf yang masih dititipkan dan belum diteruskan ke nazhir"],
						["Moderasi Doa", "Komentar dan doa yang perlu dipantau"],
					]],
					["go", [["Donasi Belum Dijurnal", "Report|Donasi Belum Dijurnal"], ["Rekap Split Pivot", "Report|Rekap Split Pivot"], ["Saldo Titipan Wakaf", "Report|Saldo Titipan Wakaf"]]],
				],
			},
			{
				id: "masalah-jurnal", judul: "Jurnal tidak terbentuk / ditahan", tags: "jurnal tidak terbentuk ditahan gerbang wakaf program cost center saldo amil",
				isi: [
					["table", ["Gejala", "Penyebab", "Tindakan"], [
						["Tidak ada jurnal", "Posting belum dinyalakan", "Nyalakan di Pengaturan Donasi (setelah akuntan setuju)"],
						["Donasi masuk daftar Belum Dijurnal", "Program kampanye kosong, atau jenis dana wakaf/fidyah/qurban", "Isi Program di kampanye; untuk wakaf/qurban jurnal diblokir sementara"],
						["Fee berstatus Ditahan", "Saldo Dana Amil belum cukup", "Tunggu hak amil terkumpul lalu proses ulang"],
					]],
				],
			},
		],
	},
	{
		id: "wakaf", ikon: "landmark", judul: "Zakat, Wakaf &amp; Qurban", warna: "#047857",
		ringkas: "Penerusan wakaf, harga emas, zakat, qurban.",
		topik: [
			{
				id: "wakaf", judul: "Wakaf &amp; Penerusan Wakaf", tags: "wakaf nazhir penerusan titipan bwi saldo bukti transfer mode",
				isi: [
					["p", "Dana wakaf diterima lembaga sebagai <b>titipan</b>, lalu diteruskan ke nazhir. Catat setiap penerusan di <b>Penerusan Wakaf</b>: kampanye wakaf, tanggal kirim, jumlah, nazhir tujuan (Mitra), nomor registrasi BWI, referensi/bukti transfer."],
					["steps", [
						"Buka laporan <b>Saldo Titipan Wakaf</b> untuk melihat saldo per kampanye.",
						"Buat <b>Penerusan Wakaf</b> baru, isi jumlah dan unggah bukti transfer.",
						"Kirim (Submit). Dokumen terkirim tidak bisa diubah; gunakan Amend bila perlu koreksi.",
					]],
					["warn", "Jurnal untuk dana wakaf saat ini diblokir oleh gerbang jurnal sampai aturannya disahkan akuntan."],
					["go", [["Penerusan Wakaf", "List|Penerusan Wakaf"], ["Saldo Titipan Wakaf", "Report|Saldo Titipan Wakaf"]]],
				],
			},
			{
				id: "emas", judul: "Harga emas (nisab zakat)", tags: "harga emas nisab zakat maal kalkulator stale perbarui",
				isi: [
					["p", "<b>Harga Emas</b> dipakai kalkulator zakat. Field: harga per gram, sumber, label pembaruan, waktu ambil, dan tanda <b>Stale</b> bila data sudah usang."],
					["tip", "Periksa tanggal pembaruan secara berkala. Harga yang usang membuat perhitungan nisab meleset."],
					["go", [["Harga Emas", "List|Harga Emas"]]],
				],
			},
			{
				id: "qurban", judul: "Qurban &amp; fidyah", tags: "qurban fidyah hewan pesanan kampanye fitur aktif",
				isi: [
					["p", "Fitur Qurban dinyalakan di <b>Pengaturan Fitur</b>. Pesanan qurban masuk sebagai donasi biasa dengan jenis dana yang sesuai."],
					["warn", "Jenis dana fidyah dan qurban belum dijurnal otomatis (diblokir gerbang jurnal)."],
					["go", [["Pengaturan Fitur", "Form|Pengaturan Fitur"]]],
				],
			},
		],
	},
	{
		id: "rutin", ikon: "repeat", judul: "Sedekah Rutin &amp; Gamifikasi", warna: "#c2410c",
		ringkas: "Jadwal rutin, pengingat, misi, level, hadiah.",
		topik: [
			{
				id: "jadwal", judul: "Jadwal sedekah rutin", tags: "sedekah rutin jadwal harian mingguan bulanan pengingat jeda streak whatsapp eksekusi",
				isi: [
					["p", "Donatur membuat jadwal sendiri dari situs. Di Desk, <b>Jadwal Rutin</b> menampilkan frekuensi, jam, nominal, metode, status, streak, dan riwayat jeda."],
					["ul", ["Pengingat dikirim lewat WhatsApp/email sesuai pilihan donatur; hasil kirim tercatat di <b>Log Pengingat Rutin</b>.", "Donatur bisa menjeda atau membatalkan sendiri. Petugas cukup memantau.", "Jangan mengubah <b>Eksekusi berikut</b> manual kecuali untuk perbaikan."]],
					["go", [["Jadwal Rutin", "List|Jadwal Rutin"], ["Log Pengingat", "List|Log Pengingat Rutin"]]],
				],
			},
			{
				id: "gamifikasi", judul: "Misi, level &amp; hadiah", tags: "gamifikasi misi kebaikan poin level hadiah klaim sponsor pool jalan kebaikan dzikir",
				isi: [
					["p", "Donatur mengumpulkan poin dari donasi dan misi, naik level, lalu menukar poin dengan hadiah."],
					["table", ["Menu", "Fungsi"], [
						["Misi Kebaikan", "Tugas (dzikir, bagikan, dll.) dengan target dan voucher; bisa dikaitkan ke kampanye dan pool sponsor"],
						["Level Gamifikasi", "Nama level dan ambang poin"],
						["Hadiah Gamifikasi", "Hadiah, biaya poin, status stok"],
						["Klaim Hadiah", "Permintaan penukaran dari donatur; proses dan ubah statusnya"],
						["Pool Sponsor Kebaikan", "Dana sponsor untuk voucher misi; pantau sisa pool"],
					]],
					["info", "Aktif/tidaknya gamifikasi, klaim hadiah, dan nilai rupiah per 1 poin diatur di <b>Pengaturan Gamifikasi</b>."],
					["go", [["Misi", "List|Misi Kebaikan"], ["Klaim Hadiah", "List|Klaim Hadiah"], ["Pengaturan Gamifikasi", "Form|Pengaturan Gamifikasi"]]],
				],
			},
		],
	},
	{
		id: "pengaturan", ikon: "sliders", judul: "Pengaturan", warna: "#475569",
		ringkas: "Pengaturan Donasi, Fitur, Beranda, Gamifikasi, OTP, wilayah.",
		topik: [
			{
				id: "donasi-set", judul: "Pengaturan Donasi", tags: "pengaturan donasi company peran platform cost center serve_ui whatsapp otp identitas pembayaran",
				isi: [
					["p", "Pusat pengaturan sistem. Bagian utamanya:"],
					["table", ["Bagian", "Isi"], [
						["Kanal OTP &amp; pengingat", "Kunci WhatsApp untuk kirim kode OTP dan pengingat"],
						["Identitas penyelenggara &amp; halaman legal", "Nama lembaga, email kontak"],
						["Wakaf nazhir", "Data nazhir bawaan"],
						["Pembayaran", "Penyedia, perusahaan, peran platform, Cost Center operasional, posting jurnal"],
						["Midtrans / Xendit / Pivot", "Kunci dan opsi tiap penyedia"],
						["Tarif Pivot &amp; Siapa menanggung biaya", "Fee, kelipatan, margin"],
					]],
					["warn", "Hanya System Manager yang boleh melihat dan mengubah kunci. Jangan menyalin kunci ke chat atau dokumen yang tersebar."],
					["go", [["Pengaturan Donasi", "Form|Pengaturan Donasi"]]],
				],
			},
			{
				id: "fitur", judul: "Pengaturan Fitur", tags: "fitur turnstile quran jar jalan kebaikan banner donasi internasional qurban video melayang popup aamiin",
				isi: [
					["p", "Menyalakan/mematikan fitur situs tanpa mengubah kode: Turnstile (anti-bot), Quran Jar, Jalan Kebaikan, ajakan sedekah rutin, banner jejak kebaikan, donasi internasional, qurban, video mini melayang, ajakan Daftar, dan popup Aamiin."],
					["tip", "Nilai bawaan sudah wajar. Ubah satu per satu, lalu cek tampilan situs setelah memuat ulang."],
					["go", [["Pengaturan Fitur", "Form|Pengaturan Fitur"]]],
				],
			},
			{
				id: "beranda", judul: "Pengaturan Beranda (menu popup)", tags: "beranda menu popup item judul aktif tombol aksi cepat",
				isi: [
					["p", "Mengatur popup menu di beranda: aktif/tidak, judul, dan daftar item (label, tautan, ikon)."],
					["go", [["Pengaturan Beranda", "Form|Pengaturan Beranda"]]],
				],
			},
			{
				id: "otp", judul: "OTP WhatsApp &amp; Turnstile", tags: "otp wa whatsapp kode login turnstile captcha bot kunci",
				isi: [
					["p", "Donatur masuk dengan kode OTP yang dikirim ke WhatsApp. Kunci layanan WhatsApp diisi di <b>Pengaturan Donasi → Kanal OTP &amp; pengingat</b>. Riwayat permintaan kode ada di <b>Permintaan OTP</b>."],
					["p", "<b>Turnstile</b> (Cloudflare) melindungi form dari bot. Aktif hanya bila <b>dua</b> hal terpenuhi: <code>turnstile_site_key</code> dan <code>turnstile_secret_key</code> ada di <code>site_config.json</code> server, <b>dan</b> saklar Turnstile menyala di Pengaturan Fitur. Pengguna yang sudah login tidak ditantang."],
					["warn", "Kunci Turnstile untuk domain lokal tidak berlaku di domain produksi. Buat kunci baru untuk domain sebenarnya."],
					["go", [["Permintaan OTP", "List|Permintaan OTP"]]],
				],
			},
			{
				id: "wilayah", judul: "Wilayah", tags: "wilayah provinsi kota negara alamat donasi internasional",
				isi: [
					["p", "Daftar wilayah dipakai pada alamat (mis. klaim hadiah) dan donasi internasional. Bawaan terpasang saat instal; ubah hanya bila perlu."],
					["go", [["Wilayah", "List|Wilayah"]]],
				],
			},
		],
	},
	{
		id: "akun", ikon: "shield", judul: "Keamanan &amp; Akun", warna: "#1d4ed8",
		ringkas: "Peran, akses, data donatur, hapus akun.",
		topik: [
			{
				id: "peran", judul: "Peran &amp; akses petugas", tags: "peran role user akses petugas akuntan system manager izin",
				isi: [
					["steps", [
						"Buat pengguna di <b>Pengguna (User)</b>.",
						"Tambahkan peran sesuai tugas: Petugas Donasi, Akuntan Donasi, Accounts Manager, atau System Manager.",
						"Beri peran paling kecil yang cukup. Hanya orang tepercaya yang jadi System Manager.",
					]],
					["go", [["Daftar Pengguna", "List|User"]]],
				],
			},
			{
				id: "data-donatur", judul: "Data donatur &amp; hapus akun", tags: "donatur data pribadi privasi hapus akun telepon email anonim",
				isi: [
					["p", "<b>Donatur</b> menyimpan nama, telepon, email, kota, dan ringkasan donasi. Perlakukan sebagai data pribadi: jangan diekspor atau dibagikan tanpa alasan."],
					["ul", ["Donatur yang memilih <b>anonim</b> tidak ditampilkan namanya di situs.", "Donatur bisa menghapus akunnya sendiri dari situs (ketik HAPUS). Datanya dianonimkan (nama jadi \"Hamba Allah\", telepon dan ucapan doa dikosongkan), jadwal rutin dibatalkan, tetapi <b>catatan donasi tetap ada</b> untuk pembukuan.", "Jangan menghapus donatur yang sudah punya donasi dari Desk; riwayat dan jurnal bisa rusak."]],
					["go", [["Daftar Donatur", "List|Donor"]]],
				],
			},
		],
	},
	{
		id: "produksi", ikon: "flag", judul: "Produksi &amp; Pemeliharaan", warna: "#9333ea",
		ringkas: "Instal, setelah instal, pembaruan, backup.",
		topik: [
			{
				id: "instal", judul: "Instal ke server", tags: "instal produksi deploy docker bench get-app opsi a b c install-app migrate",
				isi: [
					["p", "Ada tiga cara (rincian lengkap di <code>docs/DEPLOY.md</code>):"],
					["table", ["Opsi", "Cocok untuk"], [
						["A. Docker", "Cara yang sudah diuji di proyek ini"],
						["B. bench biasa", "Server bench Frappe yang sudah ada (belum diuji)"],
						["C. <code>bench get-app</code>", "Mengambil dari repo khusus app <code>donasionline</code>"],
					]],
					["info", "Setelah app terpasang dan <code>migrate</code> dijalankan, fondasi akuntansi, metode pembayaran, wilayah, kampanye sistem, halaman legal, butir survei, dan nilai bawaan terpasang otomatis."],
				],
			},
			{
				id: "setelah-instal", judul: "Yang ikut &amp; tidak ikut saat instal", tags: "seed bawaan instal baru kunci data contoh penyedia kosong posting mati",
				isi: [
					["table", ["Ikut otomatis", "TIDAK ikut (isi sendiri)"], [
						["Fondasi akuntansi, dana, metode pembayaran, wilayah", "Kunci Midtrans, Xendit, Pivot, WhatsApp, Turnstile"],
						["Kampanye sistem (sedekah umum, zakat, wakaf umum, fidyah)", "Pilihan penyedia pembayaran (kosong)"],
						["Halaman legal, butir survei, tarif bawaan", "Nama lembaga dan email kontak"],
						["Lingkungan Pivot bawaan Staging", "Menyalakan posting jurnal"],
						["", "Data contoh/dummy (opsional, jangan di produksi)"],
					]],
					["info", "Daftar isian rinci ada di <code>docs/PENGISIAN-SERVER.md</code>."],
				],
			},
			{
				id: "sebelum-live", judul: "Daftar sebelum produksi", tags: "sebelum produksi live rotasi token secret turnstile jurnal provisional uji donasi",
				isi: [
					["cek", "go2", [
						"Ganti/cabut token GitHub yang pernah dibagikan",
						"Putar (rotasi) Client Secret Pivot yang pernah dibagikan",
						"Isi nama lembaga dan email kontak",
						"Pivot: lingkungan Production + Split Merchant ID benar",
						"Pasang kunci Turnstile untuk domain produksi",
						"Uji satu donasi kecil sampai Lunas",
						"Cek Donasi Belum Dijurnal kosong setelah uji",
						"Akuntan memeriksa aturan jurnal (masih PROVISIONAL), lalu nyalakan posting",
						"Backup terjadwal aktif",
					]],
				],
			},
			{
				id: "pembaruan", judul: "Pembaruan &amp; backup", tags: "pembaruan update versi migrate backup restore rilis build ui hard reload",
				isi: [
					["steps", [
						"Backup dulu (<code>bench --site SITUS backup --with-files</code>).",
						"Tarik versi baru app, lalu <code>bench --site SITUS migrate</code>.",
						"Bila UI donatur berubah: pastikan hasil build UI ikut, lalu muat ulang keras di peramban (Cmd/Ctrl + Shift + R).",
						"Uji satu donasi kecil.",
					]],
					["tip", "Rilis ke repo dilakukan lewat <code>tools/rilis_app.sh</code>."],
				],
			},
		],
	},
	{
		id: "masalah", ikon: "wrench", judul: "Masalah Umum", warna: "#dc2626",
		ringkas: "Gejala → penyebab → tindakan.",
		topik: [
			{
				id: "tabel", judul: "Tabel gejala cepat", tags: "masalah galat error troubleshooting tidak muncul gagal banner terpotong video otp ui lama gopay",
				isi: [
					["table", ["Gejala", "Penyebab", "Tindakan"], [
						["Transfer BNI galat 400", "Kanal belum aktif di akun Pivot", "Keluarkan BNI dari daftar Bank VA"],
						["Donasi Pending terus", "Belum dibayar / webhook belum sampai", "Cek dashboard penyedia dan Permintaan Pembayaran"],
						["Jurnal tak terbentuk", "Posting mati / program kosong / jenis dana diblokir", "Lihat modul Keuangan → Jurnal tidak terbentuk"],
						["Fee Ditahan", "Saldo Dana Amil kurang", "Tunggu saldo amil cukup"],
						["GoPay/metode tak tampil", "Penyedia tak mendukung", "Normal; metode mengikuti penyedia"],
						["Banner terpotong di beranda", "Rasio gambar tak sesuai", "Banner pakai 16:9 (1280×720); kartu beranda dipotong 4:3, jaga objek utama di tengah"],
						["Video tak terputar", "ffmpeg tak ada di server, atau worker antrean long mati (konversi ke WebM tak jalan)", "Pasang ffmpeg dan pastikan queue-long berjalan, lalu unggah ulang"],
						["OTP tidak masuk", "Kunci WhatsApp salah / nomor tak valid", "Cek Pengaturan Donasi dan Permintaan OTP"],
						["Tampilan situs lama", "Cache peramban atau UI belum di-build", "Muat ulang keras; pastikan build UI ikut ter-deploy"],
					]],
				],
			},
		],
	},
];

// ===== MESIN TAMPILAN =====
const SINGLES = ["Pengaturan Donasi", "Pengaturan Fitur", "Pengaturan Beranda", "Pengaturan Gamifikasi"];
const SINONIM = [
	["bayar", "pembayaran", "payment", "transaksi"],
	["fee", "biaya", "tarif", "potongan"],
	["wa", "whatsapp", "otp"],
	["gateway", "penyedia", "provider"],
	["jurnal", "posting", "akuntansi", "pembukuan"],
	["hapus", "delete", "buang", "bersihkan"],
	["instal", "install", "deploy", "produksi", "live"],
	["donasi", "donation", "sumbangan"],
	["kampanye", "campaign", "program", "galang"],
	["error", "galat", "gagal", "masalah", "rusak"],
	["sembunyi", "nonaktif", "matikan", "disable"],
	["qris", "qr"],
	["va", "virtual", "transfer", "bank"],
	["wakaf", "nazhir", "titipan"],
	["rutin", "berulang", "langganan", "jadwal"],
];
const CHIPS = ["Buat kampanye", "Pivot", "Jurnal", "Fee", "Instal produksi", "OTP WhatsApp", "Wakaf", "Banner", "BNI galat", "Backup"];


const IKON = {
	rocket: "M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09zM12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2zM9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5",
	compass: "M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20zM16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88z",
	heart: "M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z",
	megaphone: "m3 11 18-5v12L3 14zM11.6 16.8a3 3 0 1 1-5.8-1.6",
	newspaper: "M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2Zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2M18 14h-8M15 18h-5M10 6h8v4h-8z",
	message: "M7.9 20A9 9 0 1 0 4 16.1L2 22Z",
	card: "M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM2 10h20",
	ledger: "M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2zM22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z",
	landmark: "M3 22h18M6 18v-7M10 18v-7M14 18v-7M18 18v-7M12 2 3 7h18z",
	repeat: "m17 2 4 4-4 4M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4 4-4M21 13v1a4 4 0 0 1-4 4H3",
	sliders: "M21 4h-7M10 4H3M21 12h-9M8 12H3M21 20h-5M12 20H3M14 2v4M8 10v4M16 18v4",
	shield: "M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1zM9 12l2 2 4-4",
	flag: "M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1zM4 22v-7",
	wrench: "M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z",
	tip: "M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5M9 18h6M10 22h4",
	warn: "m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3M12 9v4M12 17h.01",
	info: "M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20zM12 16v-4M12 8h.01",
	search: "M11 3a8 8 0 1 0 0 16a8 8 0 1 0 0-16zM21 21l-4.3-4.3",
	book: "M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20",
	link: "M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71",
	out: "M7 7h10v10M7 17 17 7",
	x: "M18 6 6 18M6 6l12 12",
	check: "M20 6 9 17l-5-5",
	empty: "M11 3a8 8 0 1 0 0 16a8 8 0 1 0 0-16zM21 21l-4.3-4.3M8 11h6",
};
const ic = (n, z = 20) => `<svg class="pg-svg" width="${z}" height="${z}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${IKON[n] || ""}"/></svg>`;
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const plain = (h) => String(h).replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&nbsp;/g, " ").replace(/\s+/g, " ").trim();
const norm = (s) => plain(s).toLowerCase();

function teksTopik(t) {
	const out = [];
	(t.isi || []).forEach((b) => {
		const k = b[0];
		if (k === "ul" || k === "steps") out.push(b[1].map(plain).join(" "));
		else if (k === "table") out.push(b[1].map(plain).join(" ") + " " + b[2].map((r) => r.map(plain).join(" ")).join(" "));
		else if (k === "cek") out.push(b[2].map(plain).join(" "));
		else if (k === "go") out.push(b[1].map((x) => x[0]).join(" "));
		else out.push(plain(b[1]));
	});
	return out.join(" ");
}

const INDEKS = [];
MODUL.forEach((m) => m.topik.forEach((t) => {
	INDEKS.push({ m, t, judul: norm(t.judul), tags: norm(t.tags || ""), isi: norm(teksTopik(t)), teks: teksTopik(t), modul: norm(m.judul) });
}));

function perluas(tok) {
	const s = new Set([tok]);
	SINONIM.forEach((g) => { if (g.includes(tok)) g.forEach((x) => s.add(x)); });
	return [...s];
}

function cari(q) {
	const toks = norm(q).split(/[\s,]+/).filter((x) => x.length > 0);
	if (!toks.length) return { hasil: [], toks: [] };
	const semua = new Set();
	const hasil = [];
	INDEKS.forEach((d) => {
		let skor = 0, cocokSemua = true;
		toks.forEach((tk) => {
			const alt = perluas(tk);
			let sk = 0;
			alt.forEach((a, i) => {
				const w = i === 0 ? 1 : 0.6;
				semua.add(a);
				if (d.judul.includes(a)) sk = Math.max(sk, 10 * w);
				if (d.tags.includes(a)) sk = Math.max(sk, 6 * w);
				if (d.modul.includes(a)) sk = Math.max(sk, 3 * w);
				if (d.isi.includes(a)) sk = Math.max(sk, 2 * w);
			});
			if (!sk) cocokSemua = false;
			skor += sk;
		});
		if (cocokSemua && skor > 0) hasil.push({ d, skor });
	});
	hasil.sort((a, b) => b.skor - a.skor);
	return { hasil, toks: [...semua] };
}

function tandai(teks, toks) {
	let h = esc(teks);
	const urut = toks.filter((t) => t.length > 1).sort((a, b) => b.length - a.length).map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
	if (!urut.length) return h;
	return h.replace(new RegExp("(" + urut.join("|") + ")", "gi"), "<mark>$1</mark>");
}

function cuplik(teks, toks) {
	const low = teks.toLowerCase();
	let pos = -1;
	for (const t of toks) { const i = low.indexOf(t); if (i >= 0 && (pos < 0 || i < pos)) pos = i; }
	if (pos < 0) pos = 0;
	const a = Math.max(0, pos - 60), b = Math.min(teks.length, pos + 120);
	return (a > 0 ? "… " : "") + teks.slice(a, b) + (b < teks.length ? " …" : "");
}

function buka(rute) {
	const [jenis, nama] = rute.split("|");
	if (jenis === "List") frappe.set_route("List", nama);
	else if (jenis === "Report") frappe.set_route("query-report", nama);
	else if (jenis === "Page") frappe.set_route(nama);
	else if (jenis === "Form") {
		if (SINGLES.includes(nama)) frappe.set_route("Form", nama);
		else frappe.new_doc(nama);
	}
}

function renderBlok(b, mid, tid) {
	const [k, a, c] = b;
	if (k === "p") return `<p>${a}</p>`;
	if (k === "ul") return `<ul>${a.map((x) => `<li>${x}</li>`).join("")}</ul>`;
	if (k === "steps") return `<ol class="pg-steps">${a.map((x) => `<li><span>${x}</span></li>`).join("")}</ol>`;
	if (k === "tip" || k === "warn" || k === "info") {
		const ik = ic(k, 20);
		const jd = { tip: "Tips", warn: "Awas", info: "Info" }[k];
		return `<div class="pg-call pg-${k}"><div class="pg-call-i">${ik}</div><div><b>${jd}</b><div>${a}</div></div></div>`;
	}
	if (k === "table") {
		return `<div class="pg-tw"><table class="pg-t"><thead><tr>${a.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${c.map((r) => `<tr>${r.map((s, i) => `<td data-l="${esc(plain(a[i] || ""))}">${s}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
	}
	if (k === "go") {
		return `<div class="pg-go">${a.map((x) => `<button class="pg-btn" data-rute="${esc(x[1])}">${esc(x[0])} ${ic("out", 14)}</button>`).join("")}</div>`;
	}
	if (k === "cek") {
		let saved = [];
		try { saved = JSON.parse(localStorage.getItem("panduan_donasi:" + a) || "[]"); } catch (e) { /* abaikan */ }
		const done = c.filter((_, i) => saved.includes(i)).length;
		return `<div class="pg-cek" data-key="${esc(a)}" data-n="${c.length}">
			<div class="pg-prog"><div class="pg-bar"><i style="width:${Math.round(done / c.length * 100)}%"></i></div><span>${done}/${c.length} selesai</span></div>
			${c.map((x, i) => `<label class="pg-ci${saved.includes(i) ? " on" : ""}"><input type="checkbox" data-i="${i}" ${saved.includes(i) ? "checked" : ""}><span class="pg-ck">${ic("check", 14)}</span><span>${x}</span></label>`).join("")}
			<button class="pg-reset" type="button">Atur ulang</button></div>`;
	}
	return "";
}

const CSS = `
.pg{--pg-b:#005399;--pg-bg:var(--card-bg,#fff);--pg-tx:var(--text-color,#1f272e);--pg-mu:var(--text-muted,#6b7280);--pg-bd:var(--border-color,#e5e7eb);max-width:1200px;margin:0 auto;padding:0 4px 60px;color:var(--pg-tx);font-size:14.5px;line-height:1.65}
.pg *{box-sizing:border-box}
.pg-hero{position:relative;overflow:hidden;border-radius:20px;padding:34px 34px 28px;color:#fff;background:linear-gradient(135deg,#003b73 0%,#005399 45%,#0e8bd1 100%);margin:6px 0 22px;box-shadow:0 10px 30px rgba(0,83,153,.25)}
.pg-hero:before,.pg-hero:after{content:"";position:absolute;border-radius:50%;background:rgba(255,255,255,.08)}
.pg-hero:before{width:260px;height:260px;right:-60px;top:-90px}
.pg-hero:after{width:170px;height:170px;right:130px;bottom:-100px;background:rgba(255,255,255,.06)}
.pg-hero h2{display:flex;align-items:center;gap:10px;margin:0 0 4px;font-size:26px;font-weight:800;color:#fff;letter-spacing:-.3px}
.pg-hero p{margin:0 0 18px;opacity:.9;max-width:620px}
.pg-sw{position:relative;max-width:640px;z-index:1}
.pg-sw input{width:100%;height:52px;border:0;border-radius:14px;padding:0 90px 0 48px;font-size:16px;color:#1f272e;background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.18);outline:none}
.pg-sw input:focus{box-shadow:0 0 0 3px rgba(255,255,255,.5),0 6px 18px rgba(0,0,0,.18)}
.pg-sw .pg-si{position:absolute;left:16px;top:16px;color:#64748b;display:flex}
.pg-sw kbd{position:absolute;right:13px;top:15px;min-width:22px;height:22px;padding:0 6px;display:flex;align-items:center;justify-content:center;border:1px solid #d6dde6;border-radius:6px;background:#fff;color:#8a96a5;font:600 12px/1 ui-monospace,SFMono-Regular,Menlo,monospace;pointer-events:none;transition:opacity .15s}
.pg-sw input:focus~kbd,.pg-sw input:not(:placeholder-shown)~kbd{opacity:0}
.pg-sw .pg-x{align-items:center;justify-content:center;position:absolute;right:10px;top:11px;border:0;background:#e6ebf1;border-radius:50%;width:30px;height:30px;cursor:pointer;color:#475569;display:none}
.pg-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;position:relative;z-index:1}
.pg-chip{border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.14);color:#fff;border-radius:999px;padding:4px 13px;font-size:13px;cursor:pointer;transition:.15s}
.pg-chip:hover{background:#fff;color:#005399}
.pg-hero.pg-mini{padding:16px 24px}.pg-hero.pg-mini h2{font-size:18px;margin-bottom:10px}.pg-hero.pg-mini p,.pg-hero.pg-mini .pg-chips{display:none}.pg-hero.pg-mini .pg-sw input{height:44px}.pg-hero.pg-mini .pg-si{top:12px}.pg-hero.pg-mini kbd{top:11px}
.pg-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}
.pg-card{position:relative;text-align:left;border:1px solid var(--pg-bd);background:var(--pg-bg);border-radius:16px;padding:18px 18px 16px;cursor:pointer;transition:.18s;overflow:hidden}
.pg-card:before{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:var(--c)}
.pg-card:hover{transform:translateY(-3px);box-shadow:0 12px 26px rgba(0,0,0,.1);border-color:var(--c)}
.pg-ico svg{color:var(--c)}.pg-top .pg-ico svg{color:#fff}.pg-ico{width:46px;height:46px;border-radius:13px;display:flex;align-items:center;justify-content:center;font-size:24px;background:color-mix(in srgb,var(--c) 14%,transparent);margin-bottom:10px}
.pg-card h4{margin:0 0 3px;font-size:16px;font-weight:700}
.pg-card p{margin:0 0 10px;color:var(--pg-mu);font-size:13px;line-height:1.45}
.pg-card .pg-n{font-size:12px;font-weight:600;color:var(--c)}
.pg-sec{font-size:13px;font-weight:700;color:var(--pg-mu);text-transform:uppercase;letter-spacing:.6px;margin:26px 0 12px}
.pg-quick{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
.pg-q{border:1px solid var(--pg-bd);background:var(--pg-bg);border-radius:12px;padding:11px 14px;cursor:pointer;text-align:left;transition:.15s}
.pg-q:hover{border-color:var(--pg-b);background:color-mix(in srgb,var(--pg-b) 6%,var(--pg-bg))}
.pg-q b{display:block;font-size:14px}.pg-q span{font-size:12px;color:var(--pg-mu);display:flex;align-items:center;gap:5px}
.pg-crumb{display:flex;align-items:center;gap:8px;margin:4px 0 14px;font-size:13px;color:var(--pg-mu)}
.pg-crumb a{cursor:pointer;color:var(--pg-b);font-weight:600}
.pg-wrap{display:grid;grid-template-columns:250px minmax(0,1fr);gap:26px;align-items:start}
.pg-side{position:sticky;top:130px;border:1px solid var(--pg-bd);background:var(--pg-bg);border-radius:16px;padding:14px}
.pg-side .pg-mh{display:flex;gap:10px;align-items:center;margin-bottom:10px;padding-bottom:10px;border-bottom:1px solid var(--pg-bd)}
.pg-side .pg-mh .pg-ico{margin:0;width:38px;height:38px;font-size:20px}
.pg-side .pg-mh b{font-size:15px;line-height:1.25}
.pg-side a{display:block;padding:7px 10px;border-radius:9px;color:var(--pg-tx);cursor:pointer;font-size:13.5px;border-left:3px solid transparent;margin-bottom:2px}
.pg-side a:hover{background:var(--control-bg,#f3f4f6)}
.pg-side a.on{background:color-mix(in srgb,var(--c) 12%,transparent);border-left-color:var(--c);font-weight:700;color:var(--c)}
.pg-side .pg-other{margin-top:10px;padding-top:10px;border-top:1px solid var(--pg-bd);font-size:12px;color:var(--pg-mu)}
.pg-top{border-radius:16px;padding:22px 24px;margin-bottom:18px;color:#fff;background:linear-gradient(120deg,var(--c),color-mix(in srgb,var(--c) 60%,#000));display:flex;gap:16px;align-items:center}
.pg-top .pg-ico{background:rgba(255,255,255,.2);margin:0}
.pg-top h3{margin:0;font-size:22px;font-weight:800;color:#fff}.pg-top p{margin:2px 0 0;opacity:.9}
.pg-topik{border:1px solid var(--pg-bd);background:var(--pg-bg);border-radius:16px;padding:22px 24px;margin-bottom:16px;scroll-margin-top:140px}
.pg-topik>h4{margin:0 0 12px;font-size:19px;font-weight:800;display:flex;align-items:center;gap:8px}
.pg-topik>h4 .pg-link{display:inline-flex;align-items:center;gap:5px;margin-left:auto;font-size:12px;font-weight:600;border:1px solid var(--pg-bd);background:transparent;color:var(--pg-mu);border-radius:8px;padding:2px 9px;cursor:pointer;opacity:0;transition:.15s}
.pg-topik:hover>h4 .pg-link{opacity:1}
.pg-topik p{margin:0 0 10px}.pg-topik ul{padding-left:20px;margin:0 0 10px}.pg-topik li{margin-bottom:4px}
.pg-topik code{background:var(--control-bg,#f1f5f9);border:1px solid var(--pg-bd);border-radius:6px;padding:0 6px;font-size:12.5px}
.pg-steps{list-style:none;counter-reset:s;padding:0;margin:0 0 12px}
.pg-steps li{counter-increment:s;display:flex;gap:12px;align-items:flex-start;margin-bottom:9px}
.pg-steps li:before{content:counter(s);flex:0 0 28px;height:28px;border-radius:50%;background:var(--c,var(--pg-b));color:#fff;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center;margin-top:1px}
.pg-call{display:flex;gap:12px;border-radius:12px;padding:12px 14px;margin:12px 0;border:1px solid;border-left-width:5px}
.pg-call-i{padding-top:1px;display:flex}.pg-call-i svg{flex:none}
.pg-tip{background:#ecfdf5;border-color:#34d399;color:#065f46}
.pg-warn{background:#fff7ed;border-color:#fb923c;color:#7c2d12}
.pg-info{background:#eff6ff;border-color:#60a5fa;color:#1e3a8a}
.pg-call b{display:block;font-size:12px;text-transform:uppercase;letter-spacing:.5px;margin-bottom:1px}
.pg-tw{overflow-x:auto;margin:10px 0 14px;border:1px solid var(--pg-bd);border-radius:12px}
.pg-t{width:100%;border-collapse:collapse;font-size:13.5px}
.pg-t th{background:var(--control-bg,#f3f6f9);text-align:left;padding:9px 12px;font-size:12px;text-transform:uppercase;letter-spacing:.4px;color:var(--pg-mu)}
.pg-t td{padding:9px 12px;border-top:1px solid var(--pg-bd);vertical-align:top}
.pg-t tr:nth-child(even) td{background:color-mix(in srgb,var(--pg-b) 3%,transparent)}
.pg-go{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;padding-top:12px;border-top:1px dashed var(--pg-bd)}
.pg-btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--c,var(--pg-b));background:color-mix(in srgb,var(--c,var(--pg-b)) 8%,transparent);color:var(--c,var(--pg-b));border-radius:10px;padding:6px 13px;font-weight:600;font-size:13px;cursor:pointer;transition:.15s}
.pg-btn:hover{background:var(--c,var(--pg-b));color:#fff}
.pg-cek{margin:8px 0}
.pg-prog{display:flex;align-items:center;gap:12px;margin-bottom:10px;font-size:13px;color:var(--pg-mu)}
.pg-bar{flex:1;height:10px;border-radius:99px;background:var(--control-bg,#e8edf2);overflow:hidden}
.pg-bar i{display:block;height:100%;background:linear-gradient(90deg,#10b981,#34d399);border-radius:99px;transition:width .3s}
.pg-ci{display:flex;gap:11px;align-items:flex-start;padding:9px 12px;border:1px solid var(--pg-bd);border-radius:11px;margin-bottom:7px;cursor:pointer;transition:.15s}
.pg-ci:hover{border-color:var(--pg-b)}
.pg-ci input{display:none}
.pg-ck{flex:0 0 22px;height:22px;border-radius:7px;border:2px solid var(--pg-bd);display:flex;align-items:center;justify-content:center;margin-top:1px;transition:.15s}
.pg-ci.on{background:#ecfdf5;border-color:#6ee7b7}.pg-ci.on .pg-ck{background:#10b981;border-color:#10b981}
.pg-ck svg{opacity:0;color:#fff;stroke-width:3}.pg-ci.on .pg-ck svg{opacity:1}
.pg-ci.on>span:last-child{text-decoration:line-through;opacity:.65}
.pg-reset{border:0;background:none;color:var(--pg-mu);font-size:12px;cursor:pointer;text-decoration:underline;margin-top:2px}
.pg-res{display:flex;flex-direction:column;gap:12px}
.pg-r{border:1px solid var(--pg-bd);background:var(--pg-bg);border-radius:14px;padding:14px 18px;cursor:pointer;transition:.15s;border-left:5px solid var(--c)}
.pg-r:hover{box-shadow:0 8px 20px rgba(0,0,0,.08);transform:translateX(2px)}
.pg-r .pg-rm{display:flex;align-items:center;gap:5px;font-size:12px;font-weight:700;color:var(--c);margin-bottom:2px}
.pg-r h5{margin:0 0 4px;font-size:16px;font-weight:700}
.pg-r p{margin:0;color:var(--pg-mu);font-size:13px}
.pg mark{background:#fde68a;color:inherit;border-radius:3px;padding:0 2px}
.pg-empty{text-align:center;padding:50px 20px;color:var(--pg-mu)}.pg-empty .pg-e{display:flex;justify-content:center;opacity:.5}
@media(max-width:860px){.pg-wrap{grid-template-columns:1fr}.pg-side{position:static}.pg-hero{padding:24px 20px}.pg-hero h2{font-size:22px}.pg-topik{padding:18px}
.pg-t thead{display:none}.pg-t tr{display:block;border-top:1px solid var(--pg-bd);padding:6px 0}.pg-t td{display:block;border:0;padding:3px 12px}.pg-t td:before{content:attr(data-l) ": ";font-weight:700;color:var(--pg-mu);font-size:12px}}
`;

frappe.pages["panduan-donasi"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Panduan Donasi Online"), single_column: true });
	if (!document.getElementById("pg-css")) {
		const st = document.createElement("style"); st.id = "pg-css"; st.textContent = CSS; document.head.appendChild(st);
	}
	const $root = $('<div class="pg"></div>').appendTo(page.main);
	const S = { q: "", spy: null };

	function rute() { const r = frappe.get_route(); return { m: r[1] || "", t: r[2] || "" }; }
	function pergi(m, t) {
		const a = ["panduan-donasi"]; if (m) a.push(m); if (t) a.push(t);
		const r = rute();
		if ((r.m || "") === (m || "") && (r.t || "") === (t || "")) render(); else frappe.set_route(...a);
	}

	function hero() {
		return `<div class="pg-hero${rute().m && !S.q.trim() ? " pg-mini" : ""}"><h2>${ic("book", 28)}Panduan Pengelolaan</h2>
			<p>Semua yang perlu kamu tahu untuk mengelola donasi online, per modul. Ketik topik yang dicari.</p>
			<div class="pg-sw"><span class="pg-si">${ic("search", 20)}</span><input type="text" class="pg-in" placeholder="Cari topik… mis. fee, instal, wakaf, BNI" autocomplete="off" value="${esc(S.q)}"><kbd>/</kbd><button class="pg-x" title="Hapus">${ic("x", 14)}</button></div>
			<div class="pg-chips">${CHIPS.map((c) => `<button class="pg-chip">${esc(c)}</button>`).join("")}</div></div>`;
	}

	function viewBeranda() {
		const kartu = MODUL.map((m) => `<div class="pg-card" data-m="${m.id}" style="--c:${m.warna}"><div class="pg-ico">${ic(m.ikon, 24)}</div><h4>${m.judul}</h4><p>${m.ringkas}</p><span class="pg-n">${m.topik.length} topik →</span></div>`).join("");
		const populer = [["mulai", "checklist"], ["kampanye", "buat-kampanye"], ["pembayaran", "pivot"], ["keuangan", "jurnal"], ["produksi", "sebelum-live"], ["masalah", "tabel"]]
			.map(([mi, ti]) => { const m = MODUL.find((x) => x.id === mi); const t = m && m.topik.find((x) => x.id === ti); return t ? `<div class="pg-q" data-m="${mi}" data-t="${ti}"><b>${t.judul}</b><span>${ic(m.ikon, 13)} ${m.judul}</span></div>` : ""; }).join("");
		return `<div class="pg-sec">Populer</div><div class="pg-quick">${populer}</div><div class="pg-sec">Semua modul</div><div class="pg-grid">${kartu}</div>`;
	}

	function viewModul(mid, tid) {
		const m = MODUL.find((x) => x.id === mid);
		if (!m) return viewBeranda();
		const side = `<div class="pg-side" style="--c:${m.warna}"><div class="pg-mh"><div class="pg-ico" style="--c:${m.warna}">${ic(m.ikon, 20)}</div><b>${m.judul}</b></div>${m.topik.map((t) => `<a data-t="${t.id}">${t.judul}</a>`).join("")}<div class="pg-other"><a data-home="1">← Semua modul</a></div></div>`;
		const isi = m.topik.map((t) => `<section class="pg-topik" id="t-${m.id}-${t.id}" data-t="${t.id}" style="--c:${m.warna}"><h4>${t.judul}<button class="pg-link" data-m="${m.id}" data-t="${t.id}" title="Salin tautan topik">${ic("link", 13)} Salin tautan</button></h4>${t.isi.map((b) => renderBlok(b, m.id, t.id)).join("")}</section>`).join("");
		return `<div class="pg-crumb"><a data-home="1">Panduan</a> › <span>${m.judul}</span></div><div class="pg-wrap">${side}<div><div class="pg-top" style="--c:${m.warna}"><div class="pg-ico">${ic(m.ikon, 26)}</div><div><h3>${m.judul}</h3><p>${m.ringkas}</p></div></div>${isi}</div></div>`;
	}

	function viewCari(q) {
		const { hasil, toks } = cari(q);
		if (!hasil.length) return `<div class="pg-empty"><div class="pg-e">${ic("empty", 48)}</div><h4>Tidak ada hasil untuk "${esc(q)}"</h4><p>Coba kata lain, mis. <i>fee</i>, <i>jurnal</i>, <i>instal</i>, atau pilih dari modul.</p></div>`;
		return `<div class="pg-sec">${hasil.length} topik cocok</div><div class="pg-res">${hasil.map(({ d }) => `<div class="pg-r" style="--c:${d.m.warna}" data-m="${d.m.id}" data-t="${d.t.id}"><div class="pg-rm">${ic(d.m.ikon, 13)} ${d.m.judul}</div><h5>${tandai(plain(d.t.judul), toks)}</h5><p>${tandai(cuplik(d.teks, toks), toks)}</p></div>`).join("")}</div>`;
	}

	function render() {
		const { m, t } = rute();
		const q = S.q.trim();
		const fokus = document.activeElement && document.activeElement.classList && document.activeElement.classList.contains("pg-in");
		let konten;
		if (q) konten = viewCari(q); else if (m) konten = viewModul(m, t); else konten = viewBeranda();
		$root.html(hero() + `<div class="pg-body">${konten}</div>`);
		if (fokus || q) { const el = $root.find(".pg-in")[0]; el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
		$root.find(".pg-x").css("display", q ? "flex" : "none");
		pasang(m, t, q);
	}

	function perbaruiCari() {
		// hanya ganti isi, supaya kolom ketik tidak kehilangan fokus
		const { m, t } = rute();
		const q = S.q.trim();
		const konten = q ? viewCari(q) : m ? viewModul(m, t) : viewBeranda();
		$root.find(".pg-body").html(konten);
		$root.find(".pg-x").css("display", q ? "flex" : "none");
		pasang(m, t, q);
	}

	function pasang(m, t, q) {
		if (S.spy) { S.spy.disconnect(); S.spy = null; }
		if (!q && m) {
			const link = $root.find(".pg-side a[data-t]");
			const secs = $root.find(".pg-topik").toArray();
			S.spy = new IntersectionObserver((es) => {
				es.forEach((e) => { if (e.isIntersecting) { link.removeClass("on"); link.filter(`[data-t="${e.target.dataset.t}"]`).addClass("on"); } });
			}, { rootMargin: "-25% 0px -65% 0px" });
			secs.forEach((s) => S.spy.observe(s));
			link.filter(`[data-t="${t || (secs[0] && secs[0].dataset.t)}"]`).addClass("on");
			if (t) setTimeout(() => { const el = document.getElementById(`t-${m}-${t}`); if (el) el.scrollIntoView({ behavior: "smooth", block: "start" }); }, 60);
			else window.scrollTo({ top: 0 });
		}
	}

	// ----- peristiwa -----
	$root.on("input", ".pg-in", function () { S.q = this.value; perbaruiCari(); });
	$root.on("click", ".pg-x", function () { S.q = ""; $root.find(".pg-in").val("").focus(); perbaruiCari(); });
	$root.on("click", ".pg-chip", function () { S.q = $(this).text(); $root.find(".pg-in").val(S.q); perbaruiCari(); $root.find(".pg-in").focus(); });
	$root.on("click", "[data-home]", function () { S.q = ""; pergi(); });
	$root.on("click", ".pg-card, .pg-q, .pg-r", function () { S.q = ""; pergi($(this).data("m"), $(this).data("t")); });
	$root.on("click", ".pg-side a[data-t]", function () {
		const m = rute().m, t = $(this).data("t");
		const el = document.getElementById(`t-${m}-${t}`);
		if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
		history.replaceState(null, "", `/desk/panduan-donasi/${m}/${t}`);
	});
	$root.on("click", ".pg-btn", function () { buka($(this).data("rute")); });
	$root.on("click", ".pg-link", function (e) {
		e.stopPropagation();
		const url = `${location.origin}/desk/panduan-donasi/${$(this).data("m")}/${$(this).data("t")}`;
		(navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => frappe.show_alert({ message: "Tautan disalin", indicator: "green" }), () => frappe.show_alert({ message: url }));
	});
	$root.on("change", ".pg-cek input", function () {
		const box = $(this).closest(".pg-cek"), key = "panduan_donasi:" + box.data("key");
		const on = box.find("input:checked").toArray().map((i) => +i.dataset.i);
		localStorage.setItem(key, JSON.stringify(on));
		box.find(".pg-ci").each(function () { $(this).toggleClass("on", $(this).find("input").prop("checked")); });
		const n = box.data("n");
		box.find(".pg-bar i").css("width", Math.round(on.length / n * 100) + "%");
		box.find(".pg-prog span").text(`${on.length}/${n} selesai`);
	});
	$root.on("click", ".pg-reset", function () {
		const box = $(this).closest(".pg-cek");
		localStorage.removeItem("panduan_donasi:" + box.data("key"));
		box.find("input").prop("checked", false); box.find(".pg-ci").removeClass("on");
		box.find(".pg-bar i").css("width", "0%"); box.find(".pg-prog span").text(`0/${box.data("n")} selesai`);
	});
	$(document).off("keydown.pgdonasi").on("keydown.pgdonasi", function (e) {
		if (!$root.is(":visible")) return;
		const tag = (e.target.tagName || "").toLowerCase();
		if (e.key === "/" && !["input", "textarea", "select"].includes(tag) && !e.target.isContentEditable) { e.preventDefault(); $root.find(".pg-in").focus(); }
		else if (e.key === "Escape" && $(e.target).hasClass("pg-in")) { S.q = ""; $(e.target).val("").blur(); perbaruiCari(); }
	});

	wrapper.pg_render = render;
	render();
};

frappe.pages["panduan-donasi"].on_page_show = function (wrapper) {
	if (wrapper.pg_render) wrapper.pg_render();
};

})();
