#!/usr/bin/env bash
# Source tests are copied, with only the import switched to the deterministic font fixture.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
for t in ux.spec.ts parity-and-stress.spec.ts; do
 sed 's/from "@playwright\/test"/from ".\/fixture"/' "tests/$t" > "blood-port/test-fixture/$t"
done
python blood-port/serve.py "${ASTRO_PORT:-4321}" dist & A=$!
python blood-port/serve.py "${BLOOD_PORT:-4322}" blood-dist & B=$!
trap 'kill "$A" "$B" 2>/dev/null || true' EXIT
sleep 1
npx playwright test --config blood-port/playwright.config.ts
BLOOD_URL="http://127.0.0.1:${ASTRO_PORT:-4321}" npx playwright test --config blood-port/playwright.config.ts
