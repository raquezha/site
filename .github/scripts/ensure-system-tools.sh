#!/usr/bin/env bash
# Reuse the runner's tools only after functional checks; keep the same apt
# packages as the fallback. This does not replace any build or regression gate.
set -euo pipefail
mode="${1:?compiler|parity}"
[[ "$mode" == compiler || "$mode" == parity ]]
index_ready="${2:-}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
compiler_ready() {
  command -v clang >/dev/null && command -v ld.lld >/dev/null || return 1
  local major
  major="$(clang --version | sed -nE '1s/.*clang version ([0-9]+).*/\1/p')"
  [[ "$major" =~ ^[0-9]+$ ]] && (( major >= 16 )) || return 1
  printf 'int main(void){return 0;}\n' | clang -x c - -fuse-ld=lld -o "$work/probe" >/dev/null 2>&1 &&
    "$work/probe"
}
media_ready() {
  command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null &&
    ffmpeg -version >/dev/null 2>&1 && ffprobe -version >/dev/null 2>&1
}
missing=()
if ! compiler_ready; then missing+=(clang lld); fi
if [[ "$mode" == parity ]] && ! media_ready; then missing+=(ffmpeg); fi
if (( ${#missing[@]} )); then
  if [[ "$index_ready" != index-ready ]]; then sudo apt-get update; fi
  sudo apt-get install -y "${missing[@]}"
else
  echo "Reusing working runner prerequisites."
fi
compiler_ready || { echo "Compiler/link smoke check failed after setup." >&2; exit 1; }
clang --version | sed -n '1p'
ld.lld --version
if [[ "$mode" == parity ]]; then
  media_ready || { echo "FFmpeg/ffprobe check failed after setup." >&2; exit 1; }
  ffprobe -version | sed -n '1p'
fi
