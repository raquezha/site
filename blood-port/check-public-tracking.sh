#!/usr/bin/env bash
# AGENTS.md: unpublished/draft-only media must not sneak in via a local build.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if ! git -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
 echo "No Git metadata in this disposable build input; source tracking must be checked at the original checkout."
 exit 0
fi
# Git reports untracked and ignored public assets independently. Never print raw paths
# outside this local gate; keep the diagnostic in the local run.
UNTRACKED="$(git -C "$ROOT" ls-files --others --exclude-standard -- public; git -C "$ROOT" ls-files --others --ignored --exclude-standard -- public)"
if [[ -n "$UNTRACKED" ]];then
 echo "Refusing a production-parity build with untracked or ignored public assets. Review and explicitly track only approved published media." >&2
 printf '%s\n' "$UNTRACKED" >&2
 exit 1
fi
echo "All public assets are tracked in Git."
