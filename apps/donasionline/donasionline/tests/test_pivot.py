"""Pivot: rumus biaya/split + charge dengan respons tiruan (belum diuji ke API nyata)."""
import frappe
from frappe.tests import IntegrationTestCase
from unittest.mock import patch

from donasionline import gateway

PS = "Pengaturan Donasi"


class TestPivot(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.lama = {k: frappe.db.get_single_value(PS, k) for k in ("payment_gateway", "fee_penanggung", "pivot_split_merchant_id", "pivot_client_id", "pivot_environment")}
		frappe.db.set_single_value(PS, {"payment_gateway": "Pivot", "fee_penanggung": "Lembaga", "pivot_split_merchant_id": "MID-UTAMA", "pivot_client_id": "cid-uji", "pivot_environment": "Staging"})
		frappe.clear_document_cache(PS, PS)
		frappe.db.value_cache.clear()

	def tearDown(self):
		frappe.db.set_single_value(PS, self.lama)
		frappe.clear_document_cache(PS, PS)
		frappe.db.value_cache.clear()

	def test_isi_bawaan_tarif_tidak_menimpa_isian_pemilik(self):
		from donasionline.setup import pivot_bawaan

		frappe.db.set_single_value(PS, {"pivot_fee_qris_percent": 0, "pivot_fee_va_flat": 4100, "biaya_kelipatan": 0})
		frappe.clear_document_cache(PS, PS)
		diisi = pivot_bawaan.isi()
		self.assertIn("pivot_fee_qris_percent", diisi)
		self.assertNotIn("pivot_fee_va_flat", diisi)  # isian pemilik dihormati
		self.assertEqual(float(frappe.db.get_single_value(PS, "pivot_fee_qris_percent")), 0.7)
		self.assertEqual(float(frappe.db.get_single_value(PS, "pivot_fee_va_flat")), 4100)
		self.assertEqual(pivot_bawaan.isi(), [])  # idempoten
		frappe.db.set_single_value(PS, "pivot_fee_va_flat", 3000)

	def test_provider_dan_produksi(self):
		self.assertEqual(gateway.provider(), "pivot")
		self.assertFalse(gateway.produksi())
		frappe.db.set_single_value(PS, "pivot_environment", "Production")
		frappe.clear_document_cache(PS, PS)
		frappe.db.value_cache.clear()
		self.assertTrue(gateway.produksi())

	def test_biaya_lembaga_menanggung(self):
		r = gateway.pivot_biaya(100000, "qris", False)
		self.assertEqual((r["total"], r["biaya_donor"]), (100000, 0))
		self.assertEqual(r["fee_pivot"], 700)  # 0,7%
		self.assertGreaterEqual(r["perusahaan_bersih"], 0)
		self.assertLess(r["split"], r["total"])

	def test_biaya_donor_menanggung_kelipatan_tanpa_untung(self):
		"""Nirlaba: bawaan margin 0 dan kelipatan Rp1.000. Donor membayar sedikit di atas biaya sebenarnya; perusahaan tak rugi."""
		r = gateway.pivot_biaya(100000, "bni_va", True)
		self.assertEqual(r["biaya_donor"] % 1000, 0)
		self.assertEqual(r["total"], 100000 + r["biaya_donor"])
		self.assertGreaterEqual(r["perusahaan_bersih"], 0)
		self.assertLess(r["perusahaan_bersih"], 1000)  # tidak ada keuntungan berarti
		self.assertEqual(r["split"], r["biaya_donor"])

	def test_margin_bisa_diatur(self):
		frappe.db.set_single_value(PS, {"margin_minimum": 2000, "biaya_kelipatan": 5000})
		frappe.clear_document_cache(PS, PS)
		frappe.db.value_cache.clear()
		r = gateway.pivot_biaya(100000, "qris", True)
		self.assertEqual(r["biaya_donor"] % 5000, 0)
		self.assertGreaterEqual(r["perusahaan_bersih"], 2000)
		frappe.db.set_single_value(PS, {"margin_minimum": 0, "biaya_kelipatan": 1000})

	def test_perusahaan_tidak_pernah_minus(self):
		"""Syarat utama (nirlaba): bersih perusahaan >= 0 untuk semua metode, nominal, dan penanggung biaya."""
		for kode in ("qris", "bni_va", "bca_va", "bsi_va"):
			for nominal in list(range(1000, 120001, 211)) + [500000, 5000000]:
				for donor in (False, True):
					r = gateway.pivot_biaya(nominal, kode, donor)
					self.assertGreaterEqual(r["perusahaan_bersih"], 0, (kode, nominal, donor, r))

	def test_va_khusus_lebih_mahal(self):
		self.assertEqual(gateway.pivot_biaya(50000, "bni_va", False)["fee_pivot"], 3000)
		self.assertEqual(gateway.pivot_biaya(50000, "bca_va", False)["fee_pivot"], 3250)

	def test_kanal_va_yang_tidak_dibuka_disembunyikan(self):
		frappe.db.set_single_value(PS, "pivot_va_channels", "BRI,BSI")
		frappe.clear_document_cache(PS, PS)
		frappe.db.value_cache.clear()
		self.assertTrue(gateway.pivot_didukung("bri_va"))
		self.assertFalse(gateway.pivot_didukung("bni_va"))
		self.assertTrue(gateway.pivot_didukung("qris"))
		kode = [m["code"] for m in __import__("donasionline.api.payment", fromlist=["x"]).methods()["methods"]]
		self.assertNotIn("bni_va", kode)
		frappe.db.set_single_value(PS, "pivot_va_channels", "BCA,BNI,BRI,BSI,CIMB,Mandiri,Permata")

	def test_pivot_didukung(self):
		self.assertTrue(gateway.pivot_didukung("qris"))
		self.assertTrue(gateway.pivot_didukung("bri_va"))
		self.assertFalse(gateway.pivot_didukung("gopay"))

	def test_charge_qris_mengirim_split(self):
		terkirim = {}

		def palsu(method, path, token=None, body=None):
			terkirim.update(body or {})
			return {"code": "00", "data": {"id": "pay-1", "status": "REQUIRE_ACTION", "chargeDetails": [{"qr": {"qrContent": "000201QR", "qrUrl": ""}}]}}

		m = frappe._dict(code="qris")
		with patch.object(gateway, "_pivot_token", return_value="tok"), patch.object(gateway, "_pcall", side_effect=palsu):
			out = gateway.charge("PUB-abcd", m, 100000, {"name": "A"}, frappe._dict(tanggung_biaya=0))
		self.assertEqual(out["gateway"], "pivot")
		self.assertEqual(out["qr_string"], "000201QR")
		sr = terkirim["splitRoutingConfigurations"][0]
		self.assertEqual((sr["merchantId"], sr["type"]), ("MID-UTAMA", "FIXED"))
		self.assertEqual(sr["fixedAmount"], out["_rincian"]["split"])
		self.assertEqual(terkirim["amount"]["value"], 100000)

	def test_charge_va_dan_status(self):
		def palsu(method, path, token=None, body=None):
			if method == "POST":
				return {"code": "00", "data": {"id": "pay-2", "status": "REQUIRE_ACTION", "chargeDetails": [{"virtualAccount": {"channel": "BNI", "virtualAccountNumber": "8808123"}}]}}
			return {"code": "00", "data": {"id": "pay-2", "status": "PAID", "amount": {"value": 100000}}}

		m = frappe._dict(code="bni_va")
		with patch.object(gateway, "_pivot_token", return_value="tok"), patch.object(gateway, "_pcall", side_effect=palsu):
			out = gateway.charge("PUB-efgh", m, 100000, {"name": "A"}, None)
			self.assertEqual((out["va_number"], out["va_bank"]), ("8808123", "bni"))
			pr = frappe.get_doc({"doctype": "Permintaan Pembayaran", "order_id": "PUB-efgh-1", "status": "pending", "gateway": "pivot", "raw_response": out["raw_response"]})
			with patch.object(frappe.db, "get_value", return_value=out["raw_response"]):
				self.assertEqual(gateway.fetch_status("PUB-efgh-1", "pivot"), ("paid", 100000))

	def test_charge_gagal_pesan_aman(self):
		with patch.object(gateway, "_pivot_token", side_effect=gateway.GatewayError("rahasia-internal")):
			with self.assertRaises(frappe.ValidationError) as c:
				gateway.charge("PUB-x", frappe._dict(code="qris"), 100000, {"name": "A"}, None)
		self.assertNotIn("rahasia", str(c.exception))

	def test_metode_ewallet_ditolak(self):
		with self.assertRaises(frappe.ValidationError):
			gateway.charge("PUB-y", frappe._dict(code="gopay"), 100000, {"name": "A"}, None)
