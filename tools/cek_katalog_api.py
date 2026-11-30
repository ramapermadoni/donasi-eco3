#!/usr/bin/env python3
"""Pemeriksa katalog API (jalan di host, tanpa Frappe):
 1. setiap method @frappe.whitelist di apps/donasionline/donasionline/api/*.py harus tercatat di docs/sistem/09-katalog-api-ui.md
    (sebagai `modul.fungsi`, atau `modul.a, b` / `modul.a/b` untuk beberapa sekaligus);
 2. setiap rute di ui/src/apiShim.js harus menunjuk method whitelisted yang ada.
Keluar dengan kode 1 bila ada celah. Pemakaian: python3 tools/cek_katalog_api.py [--tulis-daftar]"""
import ast
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = os.path.join(ROOT, "apps/donasionline/donasionline/api")
DOC = os.path.join(ROOT, "docs/sistem/09-katalog-api-ui.md")
SHIM = os.path.join(ROOT, "ui/src/apiShim.js")


def whitelisted():
	out = {}
	for f in sorted(glob.glob(API + "/*.py")):
		mod = os.path.basename(f)[:-3]
		t = ast.parse(open(f).read())
		for n in t.body:
			if isinstance(n, ast.FunctionDef) and any("whitelist" in ast.unparse(d) for d in n.decorator_list):
				guest = any("allow_guest=True" in ast.unparse(d) for d in n.decorator_list)
				out[f"{mod}.{n.name}"] = guest
	return out


def tercatat(doc, mod, fn):
	if f"{mod}.{fn}" in doc:
		return True
	# bentuk ringkas: `modul.a`, `b`  atau  modul.a / b / c
	for m in re.finditer(r"%s\.\w+(?:\s*(?:,|/|dan)\s*`?\w+`?)+" % re.escape(mod), doc):
		if re.search(r"\b%s\b" % re.escape(fn), m.group(0)):
			return True
	return False


def main():
	w = whitelisted()
	doc = open(DOC).read()
	masalah = []
	for k in w:
		mod, fn = k.split(".")
		if not tercatat(doc, mod, fn):
			masalah.append(f"method belum ada di 09: {k}")
	shim = open(SHIM).read()
	for fn in sorted(set(re.findall(r"^\s*\['(?:GET|POST|PUT|PATCH)', /.*?/, '([\w.]+)'", shim, re.M))):
		if fn not in w:
			masalah.append(f"rute shim menunjuk method yang tidak whitelisted: {fn}")
	if "--tulis-daftar" in sys.argv:
		for k, g in w.items():
			print(("tamu " if g else "login"), k)
	print(f"{len(w)} method whitelisted diperiksa.")
	for m in masalah:
		print("-", m)
	return 1 if masalah else 0


if __name__ == "__main__":
	sys.exit(main())
