#!/usr/bin/env bash
# Fresh scratch, real site inputs, no git commit, remote push or publish.
# Prerequisites: Blood 0.0.25, Clang >=16, Node/npm, Chromium, Python+Pillow+lxml.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:?usage: blood-port/run-parity-gate.sh /absolute/new-evidence-directory}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
if [[ -n "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]];then echo "Evidence directory must be empty." >&2;exit 1;fi
"$ROOT/blood-port/check-public-tracking.sh" > "$OUT/public-tracking.log"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/blood-parity.XXXXXX")"
trap 'rm -rf -- "$WORK"' EXIT
# Copy current working sources, not only committed content. Never touch source dist.
for p in src public media tests tokens astro.config.mjs package.json package-lock.json tsconfig.json;do cp -a "$ROOT/$p" "$WORK/";done
cd "$ROOT"
tar --exclude='blood-port/evidence*' --exclude='blood-port/extended-evidence' --exclude='blood-port/test-fixture/*.spec.ts' --exclude='blood-port/test-fixture/reference-snapshots' --exclude='blood-port/font-fixture' --exclude='blood-port/test-results' -cf - blood-port | tar -xf - -C "$WORK"
cd "$WORK"
export ASTRO_TELEMETRY_DISABLED=1
npm ci --no-audit --no-fund > "$OUT/npm-ci.log" 2>&1
npm run build > "$OUT/astro-build.log" 2>&1
BLOODSITE_BIN="$WORK/bloodsite" blood-port/build.sh "$WORK/blood-dist" > "$OUT/blood-build.log" 2>&1
python blood-port/check-output.py . > "$OUT/output.json"
python blood-port/check-code-colors.py dist blood-dist > "$OUT/code-colors.json"
python blood-port/check-fixture.py "$WORK/bloodsite" > "$OUT/draft-fixture.json"
blood-port/fetch-font-fixture.sh > "$OUT/fonts.log"
python blood-port/serve.py 4321 dist > "$OUT/astro-server.log" 2>&1 & A=$!
python blood-port/serve.py 4322 blood-dist > "$OUT/blood-server.log" 2>&1 & B=$!
trap 'kill "$A" "$B" 2>/dev/null || true;rm -rf -- "$WORK"' EXIT
sleep 1
node blood-port/compare.mjs "$OUT/page-screenshots"
python blood-port/compare-pixels.py "$OUT/page-screenshots"
python blood-port/check-browser-metrics.py "$OUT/page-screenshots/metrics.json"
kill "$A" "$B" 2>/dev/null || true
wait "$A" "$B" 2>/dev/null || true
trap 'rm -rf -- "$WORK"' EXIT
blood-port/run-tests.sh > "$OUT/ux-layout.log" 2>&1
# The existing screenshot-test paths are scratch-only. The script does not update repo goldens.
# Extended tests also repeat some interior checks.
EXTENDED_EVIDENCE="$OUT/interiors" CLIPBOARD_REPORT="$OUT/clipboard.json" SNAPSHOT_EVIDENCE="$OUT/original-reference-snapshots" blood-port/run-extended-tests.sh > "$OUT/original-visual-media.log" 2>&1
python blood-port/run-future-corpus.py "$WORK/bloodsite" "$OUT/future-corpus"
echo "All actual-site and future-corpus gates passed. No deployment performed."
