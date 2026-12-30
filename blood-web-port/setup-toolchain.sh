#!/usr/bin/env bash
# Linux x86_64 only. Install into a new caller-chosen directory, never system-wide.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/read-pins.sh"
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo "Use a verified official compiler release for your platform." >&2;exit 1; }
OUT="${1:?usage: setup-toolchain.sh /absolute/empty-directory}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
[[ -z "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]] || { echo "Compiler directory not empty" >&2;exit 1; }
ARCHIVE="blood-${BLOOD_VERSION#v}-linux-x86_64.tar.gz"
BASE="https://github.com/anomalyco/blood/releases/download/$BLOOD_VERSION"
curl -fsSL --retry 2 "$BASE/$ARCHIVE" -o "$OUT/$ARCHIVE"
curl -fsSL --retry 2 "$BASE/SHA256SUMS.txt" -o "$OUT/SHA256SUMS.txt"
(cd "$OUT"; grep -E "^[a-fA-F0-9]{64} [ *]$ARCHIVE$" SHA256SUMS.txt | sha256sum -c -; tar -xzf "$ARCHIVE")
"$OUT/blood" --version | grep -F "blood ${BLOOD_VERSION#v} "
