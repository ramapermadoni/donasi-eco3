"""/api/captcha/config: kunci publik widget (hanya site key; secret tidak pernah keluar)."""
import frappe

from donasionline import captcha


@frappe.whitelist(allow_guest=True)
def config():
	return {"enabled": captcha.enabled(), "siteKey": captcha.site_key() if captcha.enabled() else ""}
