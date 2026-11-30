#!/usr/bin/env bash
# Pindai baris yang DITAMBAHKAN (bukan seluruh berkas) untuk pola rahasia. Pemakaian:
#   tools/pindai_rahasia.sh              -> pindai perubahan staged + belum di-stage
#   tools/pindai_rahasia.sh <rentang>    -> pindai commit dalam rentang, mis. origin/main..HEAD
set -euo pipefail
POLA='(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|SB-Mid-server-[A-Za-z0-9_-]{10,}|Mid-server-[A-Za-z0-9_-]{10,}|wa_[0-9a-f]{40,}|0x4AAAAAA[A-Za-z0-9_-]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)'
if [ $# -ge 1 ]; then DIFF=$(git log -p --no-color "$1" 2>/dev/null || true); else DIFF=$(git diff --no-color HEAD 2>/dev/null || true); fi
HIT=$(printf '%s\n' "$DIFF" | grep -E '^\+' | grep -vE '^\+\+\+' | grep -E "$POLA" || true)
if [ -n "$HIT" ]; then
  echo "DITOLAK: ada pola rahasia pada baris yang ditambahkan ($(printf '%s\n' "$HIT" | wc -l | tr -d ' ') baris). Isi tidak ditampilkan." >&2
  exit 1
fi
echo "pindai rahasia: bersih"
