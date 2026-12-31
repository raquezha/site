#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
for t in ux.spec.ts parity-and-stress.spec.ts screenshots.spec.ts media-guardrails.spec.ts; do
 sed 's/from "@playwright\/test"/from ".\/fixture"/' "tests/$t" > "blood-port/test-fixture/$t"
done
# Only redirect the static artifact location and portable scene URL; assertions stay intact.
sed 's/from "@playwright\/test"/from ".\/fixture"/;s/path.join(root, "dist")/path.resolve(process.env.BLOOD_STATIC_DIR ?? path.join(root, "dist"))/' tests/tokens.spec.ts > blood-port/test-fixture/tokens.spec.ts
python - <<'PY'
from pathlib import Path
s=Path('tests/figure-gemini-nocapture.spec.ts').read_text().replace('from "@playwright/test"','from "./fixture"').replace('file:///Users/raquezha/RQZ/personal/site/media/scenes/gemini-nocapture-loop/scene.html',Path('media/scenes/gemini-nocapture-loop/scene.html').resolve().as_uri())
Path('blood-port/test-fixture/figure-gemini-nocapture.spec.ts').write_text(s)
PY
python blood-port/serve.py "${ASTRO_PORT:-4321}" dist & A=$!
python blood-port/serve.py "${BLOOD_PORT:-4322}" blood-dist & B=$!
trap 'kill "$A" "$B" 2>/dev/null || true' EXIT
sleep 1
BLOOD_URL="http://127.0.0.1:${ASTRO_PORT:-4321}" npx playwright test --config blood-port/visual-regression.config.ts --update-snapshots
npx playwright test --config blood-port/visual-regression.config.ts
BLOOD_STATIC_DIR="$PWD/blood-dist" npx playwright test --config blood-port/playwright.config.ts tokens.spec.ts media-guardrails.spec.ts figure-gemini-nocapture.spec.ts
EVIDENCE="${EXTENDED_EVIDENCE:-blood-port/extended-evidence}"
node blood-port/compare-interiors.mjs "$EVIDENCE"
python blood-port/compare-pixels.py "$EVIDENCE"
python blood-port/check-interior-health.py "$EVIDENCE/interiors-metrics.json"
if [[ -n "${CLIPBOARD_REPORT:-}" ]];then node blood-port/check-clipboard.mjs > "$CLIPBOARD_REPORT";else node blood-port/check-clipboard.mjs;fi
if [[ -n "${SNAPSHOT_EVIDENCE:-}" ]];then cp -a blood-port/test-fixture/reference-snapshots "$SNAPSHOT_EVIDENCE";fi
