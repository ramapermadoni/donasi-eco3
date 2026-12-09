frappe.listview_settings["Donation"] = {
	add_fields: ["is_simulasi", "status"],
	get_indicator(doc) {
		const warna = { Pending: "orange", Paid: "green", Failed: "red", Expired: "gray" }[doc.status] || "blue";
		const simulasi = doc.is_simulasi ? " (Simulasi)" : "";
		return [__(doc.status) + simulasi, doc.is_simulasi ? "purple" : warna, "status,=," + doc.status];
	},
};
