#!/usr/bin/env bash
# Verify the checked-in test-only font fixture without contacting Google Fonts.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c blood-port/font-fixture.sha256
else
  shasum -a 256 -c blood-port/font-fixture.sha256
fi
