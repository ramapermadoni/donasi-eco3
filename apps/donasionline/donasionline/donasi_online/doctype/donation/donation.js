frappe.ui.form.on("Donation", {
	refresh(frm) {
		if (frm.doc.is_simulasi) {
			frm.dashboard.set_headline(__("Transaksi SIMULASI: tidak ada uang yang masuk."), "orange");
		}
		if (!frm.is_new() && frm.doc.__onload && frm.doc.__onload.bisa_simulasi) {
			frm.add_custom_button(__("Simulasikan Lunas"), () => {
				frappe.confirm(__("Tandai donasi {0} lunas sebagai SIMULASI? Tidak ada uang yang masuk.", [frm.doc.name]), () => {
					frm.call({ doc: frm.doc, method: "simulasikan_lunas", freeze: true }).then(() => frm.reload_doc());
				});
			});
		}
	},
});
