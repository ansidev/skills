#!/bin/sh

if [ "$#" -ne 1 ]; then
  printf 'Usage: %s <worktree-path>\n' "$0" >&2
  exit 2
fi

WORKTREE_PATH=$1
cd "$WORKTREE_PATH"
status=$?
if [ "$status" -ne 0 ]; then
  printf 'Failed command: cd %s (exit %s)\n' "$WORKTREE_PATH" "$status" >&2
  exit "$status"
fi

CODEGRAPH_STATUS=$(codegraph status --json)
status=$?
if [ "$status" -ne 0 ]; then
  printf 'Failed command: codegraph status --json (exit %s) in %s\n' "$status" "$WORKTREE_PATH" >&2
  exit "$status"
fi

CODEGRAPH_INITIALIZED=$(printf '%s\n' "$CODEGRAPH_STATUS" | jq -r '.initialized | if type == "boolean" then tostring else error("missing initialized boolean") end')
status=$?
if [ "$status" -ne 0 ]; then
  printf 'Failed to read initialized state from codegraph status --json in %s (exit %s)\n' "$WORKTREE_PATH" "$status" >&2
  exit "$status"
fi

if [ "$CODEGRAPH_INITIALIZED" != true ]; then
  codegraph init
  status=$?
  if [ "$status" -ne 0 ]; then
    printf 'Failed command: codegraph init (exit %s) in %s\n' "$status" "$WORKTREE_PATH" >&2
    exit "$status"
  fi

  exit 0
fi

codegraph index
status=$?
if [ "$status" -ne 0 ]; then
  printf 'Failed command: codegraph index (exit %s) in %s\n' "$status" "$WORKTREE_PATH" >&2
fi
exit "$status"
