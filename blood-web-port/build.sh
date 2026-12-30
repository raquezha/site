#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
"$ROOT/blood-port/check-public-tracking.sh"
OUT="${1:-$ROOT/web-dist}"
mkdir -p "$OUT";OUT="$(cd "$OUT" && pwd)"
[[ -z "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]] || { echo "Output directory must be empty: $OUT" >&2;exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
"$ROOT/blood-web-port/compile.sh" web "$WORK/bloodwebsite"
"$WORK/bloodwebsite" "$ROOT" "$OUT"
if [[ -n "${BLOODWEB_BIN:-}" ]];then cp "$WORK/bloodwebsite" "$BLOODWEB_BIN";fi
