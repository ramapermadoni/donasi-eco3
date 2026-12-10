import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_months, get_first_day, getdate, nowdate

from donasionline.api import campaign, content
from donasionline.setup import demo
from donasionline.tests.test_w4_jurnal import mk


class TestLaporanDonaturBulanan(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_teman_disaring_per_bulan(self):
		from donasionline.setup import seed

		co = seed.run()
		a, b = mk(co, "infak_bebas", 11000), mk(co, "infak_bebas", 22000)
		for d, tgl in ((a, "2019-05-10 10:00:00"), (b, "2019-06-20 10:00:00")):
			d.db_set({"status": "Paid", "paid_at": tgl})

		mei, juni, juli = (campaign.teman(bulan=m, limit=50) for m in ("2019-05", "2019-06", "2019-07"))
		self.assertEqual([r["amount"] for r in mei["rows"]], ["Rp11.000"])  # hanya donasi bulan itu
		self.assertEqual([r["amount"] for r in juni["rows"]], ["Rp22.000"])
		self.assertEqual((mei["total"], juni["total"], juli["total"]), (1, 1, 0))
		self.assertEqual(juli["rows"], [])
		# batas bulan: 1 Juni 00:00 masuk Juni, bukan Mei
		a.db_set("paid_at", "2019-06-01 00:00:00")
		self.assertEqual(campaign.teman(bulan="2019-05")["total"], 0)
		self.assertEqual(campaign.teman(bulan="2019-06")["total"], 2)
		self.assertGreaterEqual(campaign.teman(limit=1)["total"], 2)  # tanpa bulan = semua

	def test_bulan_tak_valid_ditolak(self):
		with self.assertRaises(frappe.ValidationError):
			campaign.teman(bulan="2026-13")
		with self.assertRaises(frappe.ValidationError):
			campaign.teman(bulan="bukan-bulan")

	def test_laporan_list_memuat_bulan_dan_demo_bertaut_nyata(self):
		frappe.get_doc({"doctype": "Laporan Donasi", "judul": "Uji periode", "periode": "2026-03-17"}).insert()
		item = next(i for i in content.laporan_list(limit=50)["items"] if i["judul"] == "Uji periode")
		self.assertEqual(item["bulan"], "2026-03")
		self.assertIsNone(frappe.get_doc({"doctype": "Laporan Donasi", "judul": "Uji tanpa periode"}).insert().periode)

		demo.pasang(commit=0)
		rows = frappe.get_all("Laporan Donasi", {"judul": ["like", "[Contoh] Laporan donasi%"]}, ["periode", "url_laporan", "url_donatur"])
		self.assertEqual(len(rows), 3)
		for r in rows:
			self.assertTrue(r.periode)
			self.assertTrue(r.url_laporan.startswith("/contoh/laporan/") and r.url_laporan.endswith(".pdf"))
			self.assertFalse(r.url_donatur)  # tombol List Donatur memakai periode, bukan tautan
			self.assertNotIn("invalid", r.url_laporan)
