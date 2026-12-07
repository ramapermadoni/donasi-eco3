import frappe
from frappe.tests import IntegrationTestCase

from donasionline.api import auth, video


class TestVideo(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.v = frappe.get_doc({"doctype": "Video Donasi", "src": "/files/uji-vid.mp4", "caption": "uji", "likes": "10", "comments": "2"}).insert(ignore_permissions=True)
		self.donor = [self._donor(f"0812{n}".ljust(12, "0"), f"Donor Uji {n}") for n in (1, 2, 3, 4)]

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _donor(self, phone, nama):
		u = frappe.get_doc({"doctype": "User", "email": f"{phone}@donor.test", "first_name": nama, "send_welcome_email": 0, "enabled": 1}).insert(ignore_permissions=True)
		d = frappe.get_doc({"doctype": "Donor", "full_name": nama, "phone": "62" + phone[1:], "user": u.name}).insert(ignore_permissions=True)
		return d

	def masuk(self, i):
		frappe.set_user(self.donor[i].user)

	def test_alur_suka_simpan_komentar(self):
		vid = self.v.name
		# tamu: hitungan dasar, tak bisa beraksi
		frappe.set_user("Guest")
		self.assertEqual(video.state()[vid], {"likes": 10, "comments": 2, "liked": False, "saved": False})
		with self.assertRaises(frappe.AuthenticationError):
			video.toggle(vid, "suka")
		with self.assertRaises(frappe.AuthenticationError):
			video.comment_add(vid, "halo")
		# suka dan batal
		self.masuk(0)
		r = video.toggle(vid, "suka")
		self.assertEqual((r["active"], r["likes"]), (True, 11))
		self.assertTrue(video.state()[vid]["liked"])
		self.masuk(1)
		self.assertEqual(video.toggle(vid, "suka")["likes"], 12)
		self.masuk(0)
		r = video.toggle(vid, "suka")
		self.assertEqual((r["active"], r["likes"]), (False, 11))
		# simpan: tak mengubah suka, milik pribadi
		self.assertTrue(video.toggle(vid, "simpan")["active"])
		self.assertTrue(video.state()[vid]["saved"])
		self.masuk(1)
		self.assertFalse(video.state()[vid]["saved"])
		with self.assertRaises(frappe.ValidationError):
			video.toggle(vid, "hapus")
		# komentar
		r = video.comment_add(vid, "  Semoga berkah   ya  ")
		self.assertEqual(r["comment"]["text"], "Semoga berkah ya")
		self.assertTrue(r["comment"]["mine"])
		self.assertEqual(r["comments"], 3)
		with self.assertRaises(frappe.ValidationError):
			video.comment_add(vid, "   ")
		with self.assertRaises(frappe.ValidationError):
			video.comment_add(vid, "x" * 301)
		# komentar mencurigakan: disembunyikan diam-diam, penulis tetap melihat, orang lain tidak
		r = video.comment_add(vid, "hubungi 081234567890 untuk pinjol")
		self.assertEqual(r["comments"], 3)
		self.assertEqual(len(video.comments(vid)["rows"]), 2)
		self.masuk(2)
		daftar = video.comments(vid)
		self.assertEqual([c["text"] for c in daftar["rows"]], ["Semoga berkah ya"])
		self.assertFalse(daftar["rows"][0]["mine"])
		self.assertNotIn("Donor Uji 2", daftar["rows"][0]["name"])  # nama disamarkan
		# lapor: sekali per donor, 3 donor berbeda menyembunyikan
		cid = daftar["rows"][0]["id"]
		video.comment_report(cid)
		self.assertTrue(video.comment_report(cid).get("already"))
		self.masuk(0)
		video.comment_report(cid)
		self.assertEqual(len(video.comments(vid)["rows"]), 1)
		self.masuk(3)
		video.comment_report(cid)
		self.assertEqual(frappe.db.get_value("Komentar Video", cid, "disembunyikan"), 1)
		self.assertEqual(video.state()[vid]["comments"], 2)  # dasar 2 + 0 terlihat
		self.masuk(1)
		with self.assertRaises(frappe.ValidationError):
			video.comment_report(cid)  # komentar sendiri

	def test_hapus_video_dan_akun_membersihkan_data(self):
		vid = self.v.name
		self.masuk(0)
		video.toggle(vid, "suka")
		video.comment_add(vid, "halo semua")
		frappe.set_user("Administrator")
		frappe.delete_doc("Video Donasi", vid, ignore_permissions=True, force=True)
		self.assertFalse(frappe.db.exists("Komentar Video", {"video": vid}))
		self.assertFalse(frappe.db.exists("Reaksi Video", {"target": vid}))
		v2 = frappe.get_doc({"doctype": "Video Donasi", "src": "/files/uji-vid2.mp4"}).insert(ignore_permissions=True)
		self.masuk(1)
		video.toggle(v2.name, "simpan")
		video.comment_add(v2.name, "komentar akun")
		video.hapus_milik_donor(self.donor[1].name)
		self.assertFalse(frappe.db.exists("Komentar Video", {"donor": self.donor[1].name}))
		self.assertFalse(frappe.db.exists("Reaksi Video", {"donor": self.donor[1].name}))
