#!/usr/bin/env bash
# Menerbitkan folder app (apps/donasionline) ke repo khusus app, supaya server cukup menjalankan:
#   bench get-app https://github.com/<akun>/donasionline && bench --site SITE install-app donasionline
# Pakai: tools/rilis_app.sh URL_REPO_KOSONG [cabang=main]
#   URL boleh memuat token (https://x-access-token:TOKEN@github.com/akun/donasionline.git); token tidak disimpan di mana pun.
# Aman diulang: riwayat hasil pemisahan selalu sama, jadi dorongan berikutnya hanya menambah commit baru.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
URL="${1:?isi URL repo tujuan}"; CABANG="${2:-main}"
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "Ada perubahan yang belum di-commit; commit dulu." >&2; exit 1; }
tools/pindai_rahasia.sh
git subtree split -q --prefix=apps/donasionline -b rilis-app
GIT_TERMINAL_PROMPT=0 git -c credential.helper= push "$URL" "rilis-app:refs/heads/$CABANG" 2>&1 | sed -E 's#(ghp_|github_pat_)[A-Za-z0-9_]+#***#g; s#x-access-token:[^@]+@#x-access-token:***@#g'
