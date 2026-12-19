#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
USERNAME="${1:-${API_USER:-admin}}"
PASSWORD="${2:-${API_PASS:-admin123}}"
BULAN="${BULAN:-12}"
TAHUN="${TAHUN:-2026}"

echo "==> 1. Login JWT ke ${BASE_URL}/api/v1/auth/login/"
LOGIN_JSON=$(curl -fsS -X POST "${BASE_URL}/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"${USERNAME}\",\"password\":\"${PASSWORD}\"}")

ACCESS_TOKEN=$(python3 -c 'import sys, json; print(json.load(sys.stdin)["access"])' <<< "$LOGIN_JSON")
echo "OK: Token didapat"

echo "==> 2. Uji Rekap SKDN (${BULAN}/${TAHUN})"
curl -fsS -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  "${BASE_URL}/api/v1/laporan/skdn/?bulan=${BULAN}&tahun=${TAHUN}" | python3 -m json.tool

echo "==> 3. Uji Export CSV Pemeriksaan Balita (${BULAN}/${TAHUN})"
OUT_CSV="/tmp/pemeriksaan_balita_${TAHUN}_${BULAN}.csv"
curl -fsS -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  "${BASE_URL}/api/v1/laporan/export/balita.csv?bulan=${BULAN}&tahun=${TAHUN}" \
  -o "${OUT_CSV}"

echo "OK: CSV tersimpan di ${OUT_CSV}"
head -n 5 "${OUT_CSV}"
