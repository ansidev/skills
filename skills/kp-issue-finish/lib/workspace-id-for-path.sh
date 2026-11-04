#!/usr/bin/env bash
# Extracts the Herdr workspace_id whose worktree.checkout_path equals the
# path given as $1 from a `herdr workspace list` JSON payload on stdin.
# Prints the workspace_id and exits 0 when found; exits 1 for a valid
# non-matching list; exits 2 for usage, malformed input, or an unsupported
# list envelope. Parse failures write a JSON-safe diagnostic to stderr.

set -u

target_path="${1:-}"
if [[ -z "$target_path" ]]; then
  echo "workspace path is required" >&2
  exit 2
fi

python3 -c '
import json
import sys

path = sys.argv[1]
raw = sys.stdin.read().strip()
if not raw:
    print("workspace list output was empty", file=sys.stderr)
    sys.exit(2)

try:
    payloads = [json.loads(raw)]
except json.JSONDecodeError:
    try:
        payloads = [json.loads(line) for line in raw.splitlines() if line.strip()]
    except json.JSONDecodeError as error:
        print(f"workspace list output is invalid JSON: {error.msg}", file=sys.stderr)
        sys.exit(2)


def workspace_records(payload):
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        raise ValueError("workspace list JSON must be an object or array")
    result = payload.get("result")
    if isinstance(result, dict) and isinstance(result.get("workspaces"), list):
        return result["workspaces"]
    if isinstance(payload.get("workspaces"), list):
        return payload["workspaces"]
    if "workspace_id" in payload or "worktree" in payload:
        return [payload]
    raise ValueError("workspace list JSON has no supported workspace envelope")

try:
    records = [record for payload in payloads for record in workspace_records(payload)]
except ValueError as error:
    print(str(error), file=sys.stderr)
    sys.exit(2)

for workspace in records:
    if not isinstance(workspace, dict):
        continue
    workspace_id = workspace.get("workspace_id")
    worktree = workspace.get("worktree")
    if isinstance(workspace_id, str) and isinstance(worktree, dict) and worktree.get("checkout_path") == path:
        print(workspace_id)
        sys.exit(0)

sys.exit(1)
' "$target_path"
