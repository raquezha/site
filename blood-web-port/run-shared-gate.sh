#!/usr/bin/env bash
# Isolated single-runner experiment. Performance trials run without concurrent suites.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:?usage: run-shared-gate.sh /absolute/new-evidence-directory}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
[[ -z "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]] || { echo "Evidence directory must be empty"; exit 1; }
"$ROOT/blood-port/check-public-tracking.sh"
WORK="$(mktemp -d)"
LEGACY_WORK="$(mktemp -d)"
cleanup(){ for p in "${A:-}" "${B:-}" "${C:-}" "${VISUAL:-}" "${LEGACY:-}"; do [[ -z "$p" ]] || kill "$p" 2>/dev/null || true; done; rm -rf "$WORK" "$LEGACY_WORK"; }
trap cleanup EXIT
for p in src public media tests tokens astro.config.mjs package.json package-lock.json tsconfig.json blood-port blood-web-port; do cp -a "$ROOT/$p" "$WORK/"; done
cd "$WORK"
export ASTRO_TELEMETRY_DISABLED=1
npm ci --no-audit --no-fund >"$OUT/npm-ci.log" 2>&1
npm run build >"$OUT/astro-build.log" 2>&1
blood-web-port/compile.sh native "$WORK/native-site" >"$OUT/native-compile.log" 2>&1 & NATIVE=$!
blood-web-port/compile.sh web "$WORK/web-site" >"$OUT/web-compile.log" 2>&1 & WEB=$!
compile_status=0
wait "$NATIVE" || compile_status=1
wait "$WEB" || compile_status=1
[[ "$compile_status" == 0 ]] || { echo "A compiler failed"; exit 1; }
"$WORK/native-site" "$WORK" "$WORK/blood-dist"
"$WORK/web-site" "$WORK" "$WORK/web-dist"
python blood-web-port/check-payload.py web-dist >"$OUT/payload-budget.json"
python blood-web-port/test-payload.py web-dist >"$OUT/payload-tests.log" 2>&1
for candidate in blood-dist web-dist; do python blood-port/check-code-colors.py dist "$candidate" >"$OUT/$candidate-code.json"; done
python blood-port/run-future-corpus.py "$WORK/native-site" "$OUT/future-native"
python blood-port/run-future-corpus.py "$WORK/web-site" "$OUT/future-web"
bash blood-port/fetch-font-fixture.sh >"$OUT/fonts.log"
# Copy the complete working tree and verify generated inputs before either suite runs.
cp -a --reflink=auto "$WORK/." "$LEGACY_WORK/"
inputs=(src public media tests tokens blood-port blood-web-port node_modules dist blood-dist web-dist package.json package-lock.json astro.config.mjs tsconfig.json native-site web-site)
(cd "$WORK"; find "${inputs[@]}" -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum; find "${inputs[@]}" -type l -printf '%p -> %l\n' | LC_ALL=C sort) > "$OUT/source-inputs.txt"
(cd "$LEGACY_WORK"; find "${inputs[@]}" -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum; find "${inputs[@]}" -type l -printf '%p -> %l\n' | LC_ALL=C sort) > "$OUT/legacy-inputs.txt"
cmp "$OUT/source-inputs.txt" "$OUT/legacy-inputs.txt"
python blood-web-port/bench/serve-range.py 4321 dist >"$OUT/astro-server.log" 2>&1 & A=$!
python blood-web-port/bench/serve-range.py 4322 blood-dist >"$OUT/native-server.log" 2>&1 & B=$!
python blood-web-port/bench/serve-range.py 4323 web-dist >"$OUT/web-server.log" 2>&1 & C=$!
sleep 1
python blood-web-port/bench/test-shared-merge.py >"$OUT/shared-merge-tests.log"
node blood-web-port/bench/test-scene-readiness.mjs >"$OUT/scene-readiness-tests.log"
# Run all load and mobile performance measurements before concurrent test work.
node blood-web-port/bench/browser.mjs "$OUT/load-trials" --loads-only
node blood-web-port/bench/mobile-navigation.mjs "$OUT/mobile-navigation"
# Keep the interaction-sensitive original UX tests free of concurrent browser work.
(
  cd "$LEGACY_WORK"
  mv blood-dist native-dist; ln -s web-dist blood-dist
  export ASTRO_PORT=4431 BLOOD_PORT=4432 ASTRO_URL=http://127.0.0.1:4431 BLOOD_URL=http://127.0.0.1:4432
  bash blood-port/run-tests.sh >"$OUT/original-layout.log" 2>&1
)
(
  node blood-web-port/bench/browser.mjs "$OUT/browser" --skip-loads
  node blood-web-port/bench/css-motion.mjs "$OUT/css"
  python blood-web-port/bench/merge-browser-results.py "$OUT/load-trials/browser-results.json" "$OUT/browser/browser-results.json"
  python blood-web-port/bench/check-three-way.py "$WORK" "$OUT/browser" "$OUT/css" >"$OUT/three-way.json"
  python blood-web-port/bench/test-inventory.py "$WORK" "$OUT/browser" "$OUT/css" >"$OUT/inventory-tests.log"
) >"$OUT/visual-suite.log" 2>&1 & VISUAL=$!
(
  cd "$LEGACY_WORK"
  export ASTRO_PORT=4431 BLOOD_PORT=4432 ASTRO_URL=http://127.0.0.1:4431 BLOOD_URL=http://127.0.0.1:4432
  EXTENDED_EVIDENCE="$OUT/interiors" CLIPBOARD_REPORT="$OUT/clipboard.json" SNAPSHOT_EVIDENCE="$OUT/snapshots" bash blood-port/run-extended-tests.sh >"$OUT/original-extended.log" 2>&1
) >"$OUT/legacy-suite.log" 2>&1 & LEGACY=$!
suite_status=0
wait "$VISUAL" || suite_status=1
VISUAL=
wait "$LEGACY" || suite_status=1
LEGACY=
[[ "$suite_status" == 0 ]] || { echo "A verification suite failed"; exit 1; }
kill "$A" "$B" "$C"; wait "$A" "$B" "$C" 2>/dev/null || true; A=; B=; C=
echo "Shared-runner regression gate passed."
