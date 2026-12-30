#!/usr/bin/env bash
# No publication. Fresh content builds and actual browser/fixture verification.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:?usage: run-gate.sh /absolute/new-evidence-directory}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
[[ -z "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]] || { echo "Evidence directory must be empty";exit 1; }
"$ROOT/blood-port/check-public-tracking.sh"
WORK="$(mktemp -d)"
cleanup(){ for p in "${A:-}" "${B:-}" "${C:-}";do [[ -z "$p" ]] || kill "$p" 2>/dev/null || true;done;rm -rf "$WORK"; }
trap cleanup EXIT
for p in src public media tests tokens astro.config.mjs package.json package-lock.json tsconfig.json blood-port blood-web-port; do cp -a "$ROOT/$p" "$WORK/"; done
cd "$WORK"
export ASTRO_TELEMETRY_DISABLED=1
npm ci --no-audit --no-fund >"$OUT/npm-ci.log" 2>&1
npm run build >"$OUT/astro-build.log" 2>&1
blood-web-port/compile.sh native "$WORK/native-site" >"$OUT/native-compile.log" 2>&1
blood-web-port/compile.sh web "$WORK/web-site" >"$OUT/web-compile.log" 2>&1
"$WORK/native-site" "$WORK" "$WORK/blood-dist"
"$WORK/web-site" "$WORK" "$WORK/web-dist"
python blood-web-port/check-payload.py web-dist >"$OUT/payload-budget.json"
python blood-web-port/test-payload.py web-dist >"$OUT/payload-tests.log" 2>&1
stage=${2:-full}
case "$stage" in full|browser|legacy) ;; *) exit 2 ;; esac
if [[ "$stage" != full ]]; then
  {
    git -C "$ROOT" rev-parse HEAD HEAD^{tree}
    node --version
    "$BLOOD" --version
    "$CHROMIUM" --version
    sha256sum "$BLOOD" "$CHROMIUM" "$(command -v node)" "$(command -v clang)" "$(command -v ffprobe)"
    python --version
    find dist blood-dist web-dist -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum
  } > "$OUT/inputs.txt"
fi
for candidate in blood-dist web-dist;do python blood-port/check-code-colors.py dist "$candidate" >"$OUT/$candidate-code.json";done
if [[ "$stage" != browser ]]; then
python blood-port/run-future-corpus.py "$WORK/native-site" "$OUT/future-native"
python blood-port/run-future-corpus.py "$WORK/web-site" "$OUT/future-web"
fi
bash blood-port/fetch-font-fixture.sh >"$OUT/fonts.log"
if [[ "$stage" != legacy ]]; then
python blood-web-port/bench/serve-range.py 4321 dist >"$OUT/astro-server.log" 2>&1 & A=$!
python blood-web-port/bench/serve-range.py 4322 blood-dist >"$OUT/native-server.log" 2>&1 & B=$!
python blood-web-port/bench/serve-range.py 4323 web-dist >"$OUT/web-server.log" 2>&1 & C=$!
sleep 1
node blood-web-port/bench/test-scene-readiness.mjs >"$OUT/scene-readiness-tests.log"
node blood-web-port/bench/browser.mjs "$OUT/browser"
node blood-web-port/bench/mobile-navigation.mjs "$OUT/mobile-navigation"
node blood-web-port/bench/css-motion.mjs "$OUT/css"
python blood-web-port/bench/check-three-way.py "$WORK" "$OUT/browser" "$OUT/css" >"$OUT/three-way.json"
python blood-web-port/bench/test-inventory.py "$WORK" "$OUT/browser" "$OUT/css" >"$OUT/inventory-tests.log"
kill "$A" "$B" "$C";wait "$A" "$B" "$C" 2>/dev/null || true;A=;B=;C=
fi
if [[ "$stage" != browser ]]; then
# Re-run the existing site's original 29 tests for the web candidate.
mv blood-dist native-dist;ln -s web-dist blood-dist
bash blood-port/run-tests.sh >"$OUT/original-layout.log" 2>&1
EXTENDED_EVIDENCE="$OUT/interiors" CLIPBOARD_REPORT="$OUT/clipboard.json" SNAPSHOT_EVIDENCE="$OUT/snapshots" bash blood-port/run-extended-tests.sh >"$OUT/original-extended.log" 2>&1
fi
if [[ "$stage" != full ]]; then exit 0; fi
[[ "${BENCHMARK:-0}" != 1 ]] || python blood-web-port/bench/build.py "$WORK" "$WORK/native-site" "$WORK/web-site" "$OUT/build-benchmark"
echo "Three-way regression gate passed. No publishing performed."
