frappe.ui.form.on("Pengumuman Donor", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.dikirim_pada) return;
		frm.add_custom_button(__("Kirim ke semua donor"), () => {
			frappe.confirm(__("Kirim pengumuman ini ke SEMUA donor berakun? Tidak bisa dibatalkan."), () => {
				frm.call("kirim").then((r) => {
					frappe.show_alert({ message: __("Terkirim ke {0} donor", [r.message]), indicator: "green" });
					frm.reload_doc();
				});
			});
		}).addClass("btn-primary");
		frm.dashboard.set_headline(__("Belum dikirim. Pengumuman baru terkirim setelah tombol di atas ditekan."));
	},
});
