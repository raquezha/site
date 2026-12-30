#!/usr/bin/env bash
# Parse data, do not execute the pin file as shell code.
set -euo pipefail
PINS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/pins.env"
BLOOD_VERSION="$(sed -n 's/^BLOOD_VERSION=//p' "$PINS")"
BLOOD_WEB_REF="$(sed -n 's/^BLOOD_WEB_REF=//p' "$PINS")"
BLOOD_WEB_COMMIT="$(sed -n 's/^BLOOD_WEB_COMMIT=//p' "$PINS")"
[[ "$BLOOD_VERSION" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ && "$BLOOD_WEB_REF" =~ ^[a-zA-Z0-9._/-]+$ && "$BLOOD_WEB_COMMIT" =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid Blood pins" >&2; exit 1; }
export BLOOD_VERSION BLOOD_WEB_REF BLOOD_WEB_COMMIT
