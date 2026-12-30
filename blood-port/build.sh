#!/usr/bin/env bash
# Reproducible isolated build. No Astro execution or Astro output is used.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
"$ROOT/blood-port/check-public-tracking.sh"
BLOOD="${BLOOD:-blood}"
"$BLOOD" --version | grep -q '^blood 0\.0\.25 ' || { echo 'Blood 0.0.25 required' >&2; exit 1; }
command -v "${BLOOD_CC:-clang}" >/dev/null || { echo 'Clang 16+ required (set BLOOD_CC)' >&2; exit 1; }
OUT="${1:-$ROOT/blood-dist}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
# Prevent stale pages, including drafts removed since the last build.
if [[ -n "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
  echo "Output must be an empty dedicated directory: $OUT" >&2
  exit 1
fi
WORK="$(mktemp -d "${TMPDIR:-/tmp}/raquezha-blood.XXXXXX")"
trap 'rm -rf -- "$WORK"' EXIT
git clone --depth=1 --branch v0.0.25 https://github.com/anomalyco/blood.git "$WORK/upstream"
test "$(git -C "$WORK/upstream" rev-parse HEAD)" = 427981f4d5a53da52eaa1f70b75170bd23c2de46
cat > "$WORK/upstream/workspace.blood" <<'WS'
Workspace { members: ["std", "pkg/md", "pkg/html", "pkg/ansi", "pkg/yaml", "pkg/syntax", "bloodsite"] }
WS
mkdir "$WORK/upstream/bloodsite"
cp "$ROOT"/blood-port/*.blood "$WORK/upstream/bloodsite/"
(
  cd "$WORK/upstream/bloodsite"
  "$BLOOD" build -o "$WORK/bloodsite"
)
"$WORK/bloodsite" "$ROOT" "$OUT"
if [[ -n "${BLOODSITE_BIN:-}" ]]; then cp "$WORK/bloodsite" "$BLOODSITE_BIN"; fi
