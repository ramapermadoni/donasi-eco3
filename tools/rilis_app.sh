#!/usr/bin/env bash
# Menerbitkan folder app (apps/donasionline) ke repo khusus app, supaya server cukup menjalankan:
#   bench get-app https://github.com/<akun>/donasionline && bench --site SITE install-app donasionline
# Pakai: tools/rilis_app.sh [URL_REPO] [cabang=main]
#   Tanpa token di URL: memakai kredensial yang sudah tersimpan di git (helper "store", ~/.git-credentials), tanpa kotak dialog Keychain.
#   URL boleh memuat token (https://x-access-token:TOKEN@github.com/akun/donasionline.git); token tidak disimpan di mana pun.
#   URL boleh dikosongkan bila variabel RILIS_URL sudah diisi (mis. di ~/.zshrc).
# Aman diulang: riwayat hasil pemisahan selalu sama, jadi dorongan berikutnya hanya menambah commit baru.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
URL="${1:-${RILIS_URL:-}}"; CABANG="${2:-main}"
[ -n "$URL" ] || { echo "Isi URL repo tujuan (argumen pertama atau variabel RILIS_URL)." >&2; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "Ada perubahan yang belum di-commit; commit dulu." >&2; exit 1; }
tools/pindai_rahasia.sh
git subtree split -q --prefix=apps/donasionline -b rilis-app
# URL bertoken: jangan pakai helper apa pun. Tanpa token: pakai kredensial tersimpan (helper store saja; osxkeychain bisa menggantung menunggu dialog).
case "$URL" in
  *@*) AUTH=(-c credential.helper=) ;;
  *)   AUTH=(-c credential.helper= -c credential.helper=store) ;;
esac
GIT_TERMINAL_PROMPT=0 git "${AUTH[@]}" push "$URL" "rilis-app:refs/heads/$CABANG" 2>&1 | sed -E 's#(ghp_|github_pat_)[A-Za-z0-9_]+#***#g; s#x-access-token:[^@]+@#x-access-token:***@#g'
