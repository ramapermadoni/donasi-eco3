app_name = "donasionline"
app_title = "Donasi Online"
app_publisher = "Donasi Online"
app_description = "Akuntansi dana ZIS (PSAK 409/109, 401/101) di ERPNext"
app_email = "noreply@example.com"
app_license = "mit"
required_apps = ["erpnext"]
# Ikon kartu disematkan (data URI): di setup Docker, /assets/donasionline tidak disajikan nginx (hanya erpnext/frappe), sehingga gambar rusak.
LOGO_APP = (
	"data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjMgNSAyNiAyNiIgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0Ij48Y2lyY2xlIGN4PSIxNiIgY3k9IjE4IiByPSIxMyIgZmlsbD0iIzAwNTM5OSIvPjxwYXRoIGQ9Ik0xNiAyNnMtOC01LTgtMTAuNUE0LjUgNC41IDAgMCAxIDE2IDEzYTQuNSA0LjUgMCAwIDEgOCAyLjVDMjQgMjEgMTYgMjYgMTYgMjZ6IiBmaWxsPSIjZmZmIi8+PC9zdmc+"
)
# Kartu "Donasi Online" di layar aplikasi Desk (/desk), sejajar ERPNext dan Build. Tujuan = item pertama Dock (dock/donasionline).
add_to_apps_screen = [
	{
		"name": "donasionline",
		"logo": LOGO_APP,
		"title": "Donasi Online",
		"sequence_id": 5,
		"has_permission": "donasionline.check_app_permission",
	}
]

after_install = "donasionline.setup.install.after_install"

doc_events = {
	"Journal Entry": {
		"before_submit": "donasionline.guards.validate_dana_balance",
	},
	"File": {
		"before_insert": "donasionline.media.webp_otomatis",
		"after_insert": "donasionline.media.video_setelah_simpan",
	},
	**{
		dt: {"on_update": "donasionline.media.optimasi_dokumen"}
		for dt in ("Kampanye Donasi", "Banner", "Mitra", "Penyaluran", "Artikel", "Video Donasi", "Metode Pembayaran",
			"Misi Kebaikan", "Pool Sponsor Kebaikan", "Hadiah Gamifikasi", "Survei Kepuasan")
	},
}
doc_events["Artikel"]["after_insert"] = "donasionline.notifikasi.artikel_baru"
doc_events["Penyaluran"]["after_insert"] = "donasionline.notifikasi.penyaluran_baru"
doc_events["Kampanye Donasi"]["on_update"] = ["donasionline.media.optimasi_dokumen", "donasionline.notifikasi.kampanye_baru"]
doc_events["Laporan Donasi"] = {"after_insert": "donasionline.notifikasi.laporan_baru"}
doc_events["Video Donasi"]["on_trash"] = "donasionline.api.video.hapus_terkait_video"

scheduler_events = {
	"hourly": [
		"donasionline.api.recurring.run_due",
		"donasionline.notifikasi.donasi_tertunda",
	],
	"daily": [
		"donasionline.api.recurring.purge_logs",
		"donasionline.notifikasi.bersihkan_lama",
	],
}

# Mode gabung: UI Vue (public/ui) dilayani Frappe. Dimatikan lewat Pengaturan Donasi.serve_ui.
page_renderer = ["donasionline.ui.UiRenderer"]
