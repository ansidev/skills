#!/usr/bin/env bash
# Port of dotbs zx-import's recursive default, with generated directories pruned.
set -u

if [[ $# -ne 1 || ! -d ${1:-} ]]; then
  printf 'Usage: %s WORKTREE_DIRECTORY\n' "$0" >&2
  exit 1
fi
if ! command -v zoxide >/dev/null 2>&1; then
  printf 'Error: zoxide is not installed\n' >&2
  exit 1
fi

target=$(cd -- "$1" && pwd -P) || exit 1
list=$(mktemp) || exit 1
trap 'rm -f "$list"' EXIT
if ! find "$target" \( -name .git -o -name node_modules -o -name __pycache__ -o -name .venv -o -name venv -o -name dist -o -name build -o -name out -o -name target -o -name vendor -o -name .cache -o -name .next -o -name .turbo -o -name .gradle -o -name bin -o -name obj -o -name .terraform -o -name coverage \) -prune -o -type d -print0 > "$list"; then
  printf 'Error: failed to scan: %s\n' "$target" >&2
  exit 1
fi
failed=0
while IFS= read -r -d '' directory; do
  printf 'adding: %s\n' "$directory"
  if ! zoxide add "$directory"; then
    printf 'Error: failed to add: %s\n' "$directory" >&2
    failed=1
  fi
done < "$list"
exit "$failed"
