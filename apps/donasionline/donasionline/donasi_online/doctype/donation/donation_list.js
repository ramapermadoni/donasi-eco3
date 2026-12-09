// Daftar Donation: indikator status + aksi massal catat settlement (pencairan dari Xendit/Pivot ke bank; hanya System Manager / Accounts Manager).
frappe.listview_settings["Donation"] = {
	add_fields: ["is_simulasi", "status"],
	get_indicator(doc) {
		const warna = { Pending: "orange", Paid: "green", Failed: "red", Expired: "gray" }[doc.status] || "blue";
		const simulasi = doc.is_simulasi ? " (Simulasi)" : "";
		return [__(doc.status) + simulasi, doc.is_simulasi ? "purple" : warna, "status,=," + doc.status];
	},
	onload(listview) {
		if (!frappe.user.has_role("System Manager") && !frappe.user.has_role("Accounts Manager")) return;
		listview.page.add_actions_menu_item(__("Catat Settlement"), () => {
			const names = listview.get_checked_items(true);
			if (!names.length) return frappe.msgprint(__("Pilih donasi (Paid, gateway Lainnya) terlebih dahulu."));
			frappe.call({
				method: "donasionline.settlement.ringkas",
				args: { donations: names },
				callback: (r) => {
					const m = r.message || {};
					frappe.prompt(
						[
							{ fieldname: "settlement_id", fieldtype: "Data", label: __("ID Settlement / referensi pencairan"), reqd: 1 },
							{ fieldname: "tanggal", fieldtype: "Date", label: __("Tanggal masuk bank"), default: frappe.datetime.get_today(), reqd: 1 },
							{
								fieldname: "info",
								fieldtype: "HTML",
								options: `<p>${__("Donasi diproses")}: <b>${m.jumlah_donasi}</b> (${__("dilewati")}: ${m.dilewati})<br>
								${__("Pokok")}: <b>${format_currency(m.pokok || 0)}</b> · ${__("Fee")}: <b>${format_currency(m.fee || 0)}</b><br>
								${__("Seharusnya masuk bank")}: <b>${format_currency(m.masuk_bank || 0)}</b></p>`,
							},
						],
						(v) => {
							frappe.call({
								method: "donasionline.settlement.catat",
								args: { donations: names, settlement_id: v.settlement_id, tanggal: v.tanggal },
								freeze: true,
								callback: (res) => {
									frappe.show_alert({ message: __("Settlement dicatat: {0}", [res.message.journal_entry]), indicator: "green" });
									listview.refresh();
								},
							});
						},
						__("Catat Settlement"),
						__("Posting")
					);
				},
			});
		});
	},
};
