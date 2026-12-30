#!/usr/bin/env bash
# Both native and framework generators can be compiled from the same version pins.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/blood-web-port/read-pins.sh"
VAR="${1:?usage: compile.sh native|web /absolute/binary}"
BIN="${2:?binary path required}"
[[ "$VAR" == native || "$VAR" == web ]] || exit 2
[[ "$BIN" = /* && ! -e "$BIN" ]] || { echo "Use an unused absolute binary path." >&2;exit 1; }
BLOOD="${BLOOD:-blood}"
"$BLOOD" --version | grep -F "blood ${BLOOD_VERSION#v} "
command -v "${BLOOD_CC:-clang}" >/dev/null
WORK="$(mktemp -d "${TMPDIR:-/tmp}/blood-web-build.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
# Resolve release tag to exact commit and log it. Never build moving dev HEAD.
REFS="$(git ls-remote --tags https://github.com/anomalyco/blood.git "refs/tags/$BLOOD_VERSION" "refs/tags/$BLOOD_VERSION^{}")"
COMMIT="$(printf '%s\n' "$REFS" | awk '/\^\{\}$/{print $1;found=1} END{if(!found)exit 1}' || true)"
if [[ -z "$COMMIT" ]];then COMMIT="$(printf '%s\n' "$REFS" | awk -v ref="refs/tags/$BLOOD_VERSION" '$2==ref{print $1}')";fi
[[ "$COMMIT" =~ ^[0-9a-f]{40}$ ]] || { echo "Failed to resolve release tag" >&2;exit 1; }
echo "Blood source $BLOOD_VERSION $COMMIT"
if [[ "$BLOOD_VERSION" == v0.0.25 ]];then test "$COMMIT" = 427981f4d5a53da52eaa1f70b75170bd23c2de46;fi
curl -fsSL --retry 2 "https://codeload.github.com/anomalyco/blood/tar.gz/$COMMIT" -o "$WORK/blood.tgz"
mkdir "$WORK/upstream";tar -xzf "$WORK/blood.tgz" -C "$WORK/upstream" --strip-components=1
U="$WORK/upstream"
if [[ "$VAR" == native ]];then
  echo 'Workspace { members: ["std", "pkg/md", "pkg/html", "pkg/ansi", "pkg/yaml", "pkg/syntax", "bloodsite"] }' > "$U/workspace.blood"
  mkdir "$U/bloodsite";cp "$ROOT"/blood-port/*.blood "$U/bloodsite/"
  (cd "$U/bloodsite";"$BLOOD" build -o "$BIN")
else
  echo "Blood-web source $BLOOD_WEB_REF $BLOOD_WEB_COMMIT"
  curl -fsSL --retry 2 "https://codeload.github.com/anomalyco/blood-web/tar.gz/$BLOOD_WEB_COMMIT" -o "$WORK/web.tgz"
  mkdir "$WORK/web";tar -xzf "$WORK/web.tgz" -C "$WORK/web" --strip-components=1
  cp -a "$WORK/web/pkg/web" "$WORK/web/pkg/web_build" "$U/pkg/"
  echo 'Workspace { members: ["std", "pkg/md", "pkg/html", "pkg/ansi", "pkg/yaml", "pkg/syntax", "pkg/web", "pkg/web_build", "bloodwebsite"] }' > "$U/workspace.blood"
  mkdir "$U/bloodwebsite"
  cp "$ROOT"/blood-port/{markdown,highlight}.blood "$ROOT"/blood-web-port/*.blood "$U/bloodwebsite/"
  # Ensure the compatibility copy of the parsing/metadata logic cannot drift silently.
  python "$ROOT/blood-web-port/check-shared.py"
  (cd "$U/bloodwebsite";"$BLOOD" build -o "$BIN")
fi
