#!/usr/bin/env bash
# Shared runtime detection and lifecycle adapters for kp-issue skills.

hr_json_string() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g; s/$/\\n/' | tr -d '\n'; }
# JSON string literal for data fields: quoted and escaped, no trailing newline
# escape (hr_json_string appends one for error messages).
hr_json_value() { python3 -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$1"; }

hr_ok() { printf '{"ok":true,"runtime":"%s","op":"%s","data":%s}\n' "$1" "$2" "$3"; }
hr_error() {
  local message
  message=$(hr_json_string "$4")
  printf '{"ok":false,"runtime":"%s","op":"%s","error":{"code":"%s","message":"%s"}}\n' "$1" "$2" "$3" "$message"
}
hr_fail() { hr_error "$1" "$2" "$3" "$4"; return 1; }

# Bound host-command output and redact common credential assignment forms before
# including it in a JSON error message.
hr_diagnostic() {
  printf '%s' "$1" | python3 -c '
import re
import sys

text = sys.stdin.read()
sensitive = re.compile(
    r"(?i)(token|secret|password|credential|api[ _-]?key|authorization|auth)"
)
text = "".join(
    "[REDACTED SENSITIVE DIAGNOSTIC]" + ("\n" if line.endswith("\n") else "")
    if sensitive.search(line) else line
    for line in text.splitlines(keepends=True)
)
limit = 512
suffix = " …[truncated]"
if len(text) > limit:
    text = text[: limit - len(suffix)] + suffix
print(text, end="")
'
}

# Writes the runtime to stdout. Detection is deliberate: no UI ordering/state probes.
hr_detect_runtime() {
  HR_DETECT_ERROR=""
  HR_RUNTIME=""
  if [[ "${HERDR_ENV:-}" == 1 || "${HERDR_ENV:-}" == true ]]; then
    if [[ -z "${HERDR_WORKSPACE_ID:-}" || -z "${HERDR_TAB_ID:-}" || -z "${HERDR_PANE_ID:-}" ]]; then
      HR_DETECT_ERROR="HERDR_ENV is set but HERDR_WORKSPACE_ID, HERDR_TAB_ID, and HERDR_PANE_ID are required"
    elif ! command -v herdr >/dev/null 2>&1; then
      HR_DETECT_ERROR="HERDR_ENV is set but the 'herdr' binary is not on PATH"
    else
      HR_RUNTIME=herdr-tui
      printf '%s\n' "$HR_RUNTIME"; return 0
    fi
    HR_RUNTIME=unknown
    printf '%s\n' "$HR_RUNTIME"; return 1
  fi
  if [[ "${TERM_PROGRAM:-}" == tern ]]; then
    if [[ -n "${TERN_PANE:-}" && -n "${TERN_EXE:-}" ]]; then
      HR_RUNTIME=tern
      printf '%s\n' "$HR_RUNTIME"; return 0
    fi
    HR_DETECT_ERROR="TERM_PROGRAM=tern requires TERN_PANE and TERN_EXE"
    HR_RUNTIME=unknown
    printf '%s\n' "$HR_RUNTIME"; return 1
  fi
  if [[ "${TERM_PROGRAM:-}" == ghostty || -n "${HC_TERMINAL_ID:-}" || -n "${HC_TERMINAL_SOCKET:-}" ]]; then
    if [[ "${TERM_PROGRAM:-}" != ghostty || -z "${HC_TERMINAL_ID:-}" || -z "${HC_TERMINAL_SOCKET:-}" ]]; then
      HR_DETECT_ERROR="Herdr Desktop requires TERM_PROGRAM=ghostty, HC_TERMINAL_ID, and HC_TERMINAL_SOCKET"
    elif ! command -v herdr-app >/dev/null 2>&1; then
      HR_DETECT_ERROR="Herdr Desktop session markers are set but 'herdr-app' is not on PATH"
    elif ! command -v hc >/dev/null 2>&1 || ! hc server status >/dev/null 2>&1; then
      HR_DETECT_ERROR="Herdr Desktop session markers are set but 'hc server status' failed"
    else
      HR_RUNTIME=herdr-desktop
      printf '%s\n' "$HR_RUNTIME"; return 0
    fi
    HR_RUNTIME=unknown
    printf '%s\n' "$HR_RUNTIME"; return 1
  fi
  HR_DETECT_ERROR="no supported in-session host markers were detected"
  HR_RUNTIME=unknown
  printf '%s\n' "$HR_RUNTIME"; return 1
}

hr_address() { sed -n 's/.*"address"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1; }

hr_repo_root() {
  local repo="${1:-}"
  if [[ -n "$repo" && -d "$repo" ]]; then
    # If someone passed a worktree, resolve back to the common/main checkout.
    local common
    common=$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || common=""
    if [[ -n "$common" ]]; then printf '%s\n' "${common%/.git}"; return 0; fi
    printf '%s\n' "${repo%/}"
    return 0
  fi
  if [[ -n "$repo" ]]; then
    # A bare name: resolve from cwd's repo.
    repo=""
  fi
  local common_dir
  common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
  printf '%s\n' "${common_dir%/.git}"
}

hr_repo_name() {
  local repo="${1:-}"
  if [[ -n "$repo" ]]; then
    # Accept either a bare repo name or a repo path; the name is the leaf.
    repo="${repo%/}"
    printf '%s\n' "${repo##*/}"
    return 0
  fi
  local common_dir
  common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
  printf '%s\n' "$(basename "${common_dir%/.git}")"
}

hr_worktree_root() { printf '%s' "${HR_WORKTREE_ROOT:-${HOME}/projects/worktrees}"; }

hr_git_worktree_create() {
  local issue="$1" base="$2" repo_arg="${3:-}" repo root out
  root=$(hr_repo_root "$repo_arg") || { hr_fail "$HR_RUNTIME" worktree-create WORKTREE_CREATE_FAILED "cannot resolve repo root; pass --repo"; return; }
  repo=$(hr_repo_name "$repo_arg")
  [[ -n "$repo" ]] || repo=$(basename "$root")
  if command -v wt >/dev/null 2>&1; then
    ( cd "$root" && hr_wt_worktree_create "$issue" "$base" ) ; return
  fi
  local path
  path="$(hr_worktree_root)/$repo/$issue"
  mkdir -p "$(hr_worktree_root)/$repo"
  if ! out=$(git -C "$root" worktree add "$path" -b "$issue" "$base" 2>&1); then
    hr_fail "$HR_RUNTIME" worktree-create WORKTREE_CREATE_FAILED "git worktree add failed: $(hr_diagnostic "$out")"; return
  fi
  hr_ok "$HR_RUNTIME" worktree-create "{\"worktree_path\":\"$path\",\"branch\":\"$issue\",\"base\":\"$base\"}"
}

# Worktrunk: path template resolves via wt's own config; look the path back up
# from its JSON output instead of assuming ~/projects/worktrees/<repo>/<issue>.
hr_wt_worktree_create() {
  local issue="$1" base="$2" out path
  if ! out=$(wt switch --create "$issue" --base "$base" --no-cd --no-hooks --format json -y 2>&1); then
    hr_fail "$HR_RUNTIME" worktree-create WORKTREE_CREATE_FAILED "wt switch failed: $(hr_diagnostic "$out")"; return
  fi
  path=$(printf '%s\n' "$out" | sed -n 's/.*"path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)
  if [[ -z "$path" ]]; then
    hr_fail "$HR_RUNTIME" worktree-create WORKTREE_CREATE_FAILED "wt switch returned no path: $(hr_diagnostic "$out")"; return
  fi
  hr_ok "$HR_RUNTIME" worktree-create "{\"worktree_path\":\"$path\",\"branch\":\"$issue\",\"base\":\"$base\"}"
}

# Extracts the workspace id Herdr returns after worktree create/open. The
# documented response shape nests it at .result.workspace.workspace_id; older
# flat "workspace_id" fields are still accepted as a fallback.
hr_herdr_workspace_id_from_response() {
  printf '%s' "$1" | python3 -c '
import json, sys

raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payload = json.loads(raw.splitlines()[0])
    except Exception:
        sys.exit(0)

for path in (("result", "workspace", "workspace_id"), ("result", "workspace_id"), ("workspace_id",)):
    value = payload
    for key in path:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            value = None
            break
    if isinstance(value, str) and value:
        print(value)
        sys.exit(0)

def search(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "workspace_id" and isinstance(item, str) and item:
                print(item)
                sys.exit(0)
            search(item)
    elif isinstance(value, list):
        for item in value:
            search(item)

search(payload)
'
}

# Resolves the Herdr workspace that hosts the parent repository itself
# (is_linked_worktree false and repo_root/checkout_path at the repo root).
# Issue worktree workspaces must be grouped under it; without it `herdr
# worktree create` would produce a detached top-level workspace.
hr_herdr_repo_workspace_id_for_root() {
  python3 - "$1" <<'PYEOF'
import json, os, sys

def canon(path):
    if isinstance(path, str) and path:
        return os.path.realpath(path)
    return ""

target = canon(sys.argv[1])
raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payloads = [json.loads(line) for line in raw.splitlines() if line.strip()]
    except json.JSONDecodeError:
        sys.exit(0)
else:
    payloads = [payload]

def workspace_records(value):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        for key in ("workspaces", "data", "items", "results"):
            nested = workspace_records(value.get(key))
            if nested:
                return nested
        if isinstance(value.get("result"), dict):
            return workspace_records(value["result"])
        return [value]
    return []

for payload in payloads:
    for workspace in workspace_records(payload):
        if not isinstance(workspace, dict):
            continue
        worktree = workspace.get("worktree")
        if not isinstance(worktree, dict):
            continue
        if worktree.get("is_linked_worktree") is True:
            continue
        if canon(worktree.get("repo_root")) == target or canon(worktree.get("checkout_path")) == target:
            workspace_id = workspace.get("workspace_id")
            if isinstance(workspace_id, str) and workspace_id:
                print(workspace_id)
                sys.exit(0)
sys.exit(0)
PYEOF
}

# Extracts the workspace id Herdr returns after worktree create/open. The
# documented response shape nests it at .result.workspace.workspace_id; older
# flat "workspace_id" fields are still accepted as a fallback.
hr_herdr_workspace_id_from_response() {
  printf '%s' "$1" | python3 -c '
import json, sys

raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payload = json.loads(raw.splitlines()[0])
    except Exception:
        sys.exit(0)

for path in (("result", "workspace", "workspace_id"), ("result", "workspace_id"), ("workspace_id",)):
    value = payload
    for key in path:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            value = None
            break
    if isinstance(value, str) and value:
        print(value)
        sys.exit(0)

def search(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "workspace_id" and isinstance(item, str) and item:
                print(item)
                sys.exit(0)
            search(item)
    elif isinstance(value, list):
        for item in value:
            search(item)

search(payload)
'
}

# Resolves the Herdr workspace that hosts the parent repository itself
# (is_linked_worktree false and repo_root/checkout_path at the repo root).
# Issue worktree workspaces must be grouped under it; without it `herdr
# worktree create` would produce a detached top-level workspace.
hr_herdr_repo_workspace_id_for_root() {
  python3 -c '
import json, os, sys

def canon(path):
    if isinstance(path, str) and path:
        return os.path.realpath(path)
    return ""

target = canon(sys.argv[1])
raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payloads = [json.loads(line) for line in raw.splitlines() if line.strip()]
    except json.JSONDecodeError:
        sys.exit(0)
else:
    payloads = [payload]

def workspace_records(value):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        for key in ("workspaces", "data", "items", "results"):
            nested = workspace_records(value.get(key))
            if nested:
                return nested
        if isinstance(value.get("result"), dict):
            return workspace_records(value["result"])
        return [value]
    return []

for payload in payloads:
    for workspace in workspace_records(payload):
        if not isinstance(workspace, dict):
            continue
        worktree = workspace.get("worktree")
        if not isinstance(worktree, dict):
            continue
        if worktree.get("is_linked_worktree") is True:
            continue
        if canon(worktree.get("repo_root")) == target or canon(worktree.get("checkout_path")) == target:
            workspace_id = workspace.get("workspace_id")
            if isinstance(workspace_id, str) and workspace_id:
                print(workspace_id)
                sys.exit(0)
sys.exit(0)
' "$1"
}

hr_worktree_create_tui() {
  local issue="$1" base="$2" repo="${3:-}" focus="${4:-false}" root repo_name path out workspace_id parent workspaces
  root=$(hr_repo_root "$repo") || { hr_fail herdr-tui worktree-create WORKTREE_CREATE_FAILED "cannot resolve repo root; pass --repo"; return; }
  repo_name=$(hr_repo_name "$repo")
  [[ -n "$repo_name" ]] || repo_name=$(basename "$root")
  path="$(hr_worktree_root)/$repo_name/$issue"

  # Grouping under the parent repo workspace is mandatory: `herdr workspace
  # create` would make a detached top-level workspace, so require the parent.
  workspaces=$(herdr workspace list 2>&1) || { hr_fail herdr-tui worktree-create WORKSPACE_LIST_FAILED "herdr workspace list failed: $(hr_diagnostic "$workspaces")"; return; }
  parent=$(printf '%s' "$workspaces" | hr_herdr_repo_workspace_id_for_root "$root")
  if [[ -z "$parent" ]]; then
    hr_fail herdr-tui worktree-create REPO_WORKSPACE_NOT_FOUND "no Herdr workspace hosts repository $root; open the repository workspace in Herdr first so the issue worktree can be grouped under it"
    return
  fi

  local focus_flags=()
  [[ "$focus" == false ]] && focus_flags=(--no-focus)
  if [[ -d "$path" ]]; then
    # Existing checkout (created outside Herdr): open it under the parent.
    if ! out=$(herdr worktree open --workspace "$parent" --path "$path" --label "$issue" "${focus_flags[@]}" 2>&1); then
      hr_fail herdr-tui worktree-create WORKTREE_CREATE_FAILED "herdr worktree open failed: $(hr_diagnostic "$out")"; return
    fi
  else
    # New checkout: Herdr creates the git worktree itself.
    if ! out=$(herdr worktree create --workspace "$parent" --branch "$issue" --base "$base" --label "$issue" --path "$path" "${focus_flags[@]}" 2>&1); then
      hr_fail herdr-tui worktree-create WORKTREE_CREATE_FAILED "herdr worktree create failed: $(hr_diagnostic "$out")"; return
    fi
  fi
  workspace_id=$(hr_herdr_workspace_id_from_response "$out")
  if [[ -z "$workspace_id" ]]; then
    hr_fail herdr-tui worktree-create WORKTREE_CREATE_FAILED "herdr worktree response contained no workspace id: $(hr_diagnostic "$out")"
    return
  fi
  hr_ok herdr-tui worktree-create "{\"worktree_path\":\"$path\",\"branch\":\"$issue\",\"base\":\"$base\",\"workspace_id\":\"$workspace_id\",\"parent_workspace_id\":\"$parent\",\"created\":$([[ -d "$path" ]] && printf true || printf false)}"
}

hr_worktree_create_desktop() {
  hr_git_worktree_create "$@"
}

hr_worktree_create_outside() {
  hr_git_worktree_create "$@"
}

hr_git_worktree_lookup() {
  local issue="$1" repo_arg="${2:-}" root path
  root=$(hr_repo_root "$repo_arg" 2>/dev/null) || root=""
  if command -v wt >/dev/null 2>&1 && [[ -n "$root" ]]; then
    path=$( ( cd "$root" && wt list --branches --format json 2>/dev/null ) | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
for i in d.get("items", []):
    if i.get("branch") == sys.argv[1] and i.get("worktree"):
        print(i["worktree"]["path"])
' "$issue" 2>/dev/null)
  fi
  if [[ -z "$path" ]]; then
    if [[ -n "$root" ]]; then
      path=$(git -C "$root" worktree list --porcelain 2>/dev/null | awk -v I="refs/heads/$issue" '
        /^worktree / { p=substr($0,10) }
        /^branch / { if ($2==I) { print p; exit 0 } }
      ')
    else
      path=$(git worktree list --porcelain 2>/dev/null | awk -v I="refs/heads/$issue" '
        /^worktree / { p=substr($0,10) }
        /^branch / { if ($2==I) { print p; exit 0 } }
      ')
    fi
  fi
  [[ -n "$path" ]] || { hr_fail "$HR_RUNTIME" worktree-lookup WORKTREE_NOT_FOUND "no worktree on branch $issue"; return; }
  hr_ok "$HR_RUNTIME" worktree-lookup "{\"worktree_path\":\"$path\",\"workspace_id\":null}"
}

hr_herdr_workspace_id_for_path() {
  local worktree_path="$1"
  python3 -c '
import json, sys

path = sys.argv[1]
raw = sys.stdin.read().strip()
if not raw:
    sys.exit(1)
try:
    payloads = [json.loads(raw)]
except json.JSONDecodeError:
    try:
        payloads = [json.loads(line) for line in raw.splitlines() if line.strip()]
    except json.JSONDecodeError:
        sys.exit(1)

def workspace_records(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("workspaces", "data", "items", "results"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                nested = workspace_records(value)
                if nested:
                    return nested
        result = payload.get("result")
        if isinstance(result, dict):
            nested = workspace_records(result)
            if nested:
                return nested
        return [payload]
    return []

for payload in payloads:
    for workspace in workspace_records(payload):
        if not isinstance(workspace, dict):
            continue
        workspace_id = workspace.get("workspace_id")
        worktree = workspace.get("worktree")
        if isinstance(workspace_id, str) and isinstance(worktree, dict) and worktree.get("checkout_path") == path:
            print(workspace_id)
            sys.exit(0)
sys.exit(0)
' "$worktree_path"
}

hr_worktree_lookup_tui() {
  local issue="$1" repo="${2:-}" wt_path workspace_id=null workspaces wid parser_output parser_status
  wt_path=$(hr_git_worktree_path_tui "$issue" "$repo") || { hr_fail herdr-tui worktree-lookup WORKTREE_NOT_FOUND "no worktree on branch $issue"; return; }
  workspaces=$(herdr workspace list 2>&1) || { hr_fail herdr-tui worktree-lookup WORKSPACE_LIST_FAILED "herdr workspace list failed: $(hr_diagnostic "$workspaces")"; return; }
  parser_output=$(printf '%s' "$workspaces" | hr_herdr_workspace_id_for_path "$wt_path" 2>&1)
  parser_status=$?
  case "$parser_status" in
    0) wid="$parser_output"; workspace_id="\"$wid\"" ;;
    1) ;;
    *) hr_fail herdr-tui worktree-lookup WORKSPACE_LIST_PARSE_FAILED "could not parse herdr workspace list output: $parser_output"; return ;;
  esac
  hr_ok herdr-tui worktree-lookup "{\"worktree_path\":\"$wt_path\",\"workspace_id\":$workspace_id}"
}

# Host workspace lookup is deliberately separate from Git worktree lookup.
# `not_found` is a successful lifecycle state; host query/parsing failures use
# the normal typed error envelope so callers cannot mistake them for absence.
hr_workspace_lookup_tui() {
  local issue="$1" worktree_path="${2:-}" workspaces wid
  if [[ -z "$worktree_path" ]]; then
    worktree_path=$(hr_git_worktree_path "$issue" 2>/dev/null || true)
  fi
  [[ -n "$worktree_path" ]] || { hr_ok herdr-tui workspace-lookup '{"state":"not_found","worktree_path":null}'; return; }
  workspaces=$(herdr workspace list 2>&1) || { hr_fail herdr-tui workspace-lookup WORKSPACE_LIST_FAILED "herdr workspace list failed: $(hr_diagnostic "$workspaces")"; return; }
  wid=$(printf '%s' "$workspaces" | hr_herdr_workspace_id_for_path "$worktree_path") || { hr_fail herdr-tui workspace-lookup WORKSPACE_LIST_PARSE_FAILED "could not parse herdr workspace list output"; return; }
  if [[ -n "$wid" ]]; then
    hr_ok herdr-tui workspace-lookup "{\"state\":\"found\",\"worktree_path\":\"$worktree_path\",\"workspace_id\":\"$wid\"}"
  else
    hr_ok herdr-tui workspace-lookup "{\"state\":\"not_found\",\"worktree_path\":\"$worktree_path\"}"
  fi
}

hr_git_worktree_path() {
  local issue="$1" repo="${2:-}" root path=""
  root=$(hr_repo_root "$repo" 2>/dev/null || true)
  [ -z "$root" ] && root=""
  if command -v wt >/dev/null 2>&1; then
    hr_git_worktree_lookup "$issue" >/dev/null 2>&1 && path=$(hr_git_worktree_lookup "$issue" 2>/dev/null | sed -n 's/.*"worktree_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  fi
  if [[ -z "$path" && -n "$root" ]]; then
    path=$(git -C "$root" worktree list --porcelain 2>/dev/null | awk -v I="refs/heads/$issue" '
      /^worktree / { p=substr($0,10) }
      /^branch / { if ($2==I) { print p; exit 0 } }
    ')
  fi
  # Fall back to the caller's own repository only when no target repo is known;
  # a requested repository must never be resolved against the caller's cwd.
  if [[ -z "$path" && -z "$root" ]]; then
    path=$(git worktree list --porcelain 2>/dev/null | awk -v I="refs/heads/$issue" '
      /^worktree / { p=substr($0,10) }
      /^branch / { if ($2==I) { print p; exit 0 } }
    ')
  fi
  [[ -n "$path" ]] || return 1
  printf '%s\n' "$path"
}

hr_git_worktree_path_tui() {
  hr_git_worktree_path "$@"
}

hr_worktree_lookup_desktop() { hr_git_worktree_lookup "$@"; }
hr_worktree_lookup_outside() { hr_git_worktree_lookup "$@"; }

hr_workspace_close_tui() {
  local workspace_id="$1"
  [[ -n "$workspace_id" ]] || { hr_fail herdr-tui workspace-close INVALID_ARGS "--workspace-id is required after a found workspace-lookup"; return; }
  if ! herdr workspace close "$workspace_id" >/dev/null 2>&1; then
    hr_fail herdr-tui workspace-close CLOSE_FAILED "herdr workspace close $workspace_id failed"
    return
  fi
  hr_ok herdr-tui workspace-close "{\"closed\":1,\"workspace_id\":\"$workspace_id\"}"
}

# Recognises host diagnostics that mean the target pane cannot accept an agent.
hr_pane_busy_diagnostic() {
  printf '%s' "$1" | grep -Eqi 'agent_pane_busy|not an available shell|pane[_ -]?busy|not available shell'
}

# Prints the caller's canonical checkout identity as "<repo-root>\t<branch>",
# or just "\t" when the caller is outside any git repository. All resolution
# happens against the caller's own working directory.
hr_caller_checkout() {
  local common_dir branch
  common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || { printf '\t'; return 0; }
  branch=$(git branch --show-current 2>/dev/null) || branch=""
  printf '%s\t%s\n' "${common_dir%/.git}" "$branch"
}

# Classifies the caller for planning entry. The planning skill owns the
# decision; the adapter only reports evidence. `data.context` is one of:
#   current  - verified issue worktree checkout + proven host caller identity
#   external - the caller is verifiably not the issue worktree checkout
#   unknown  - the checkout verifies but the host caller identity cannot be
#              proven (TUI missing/inconsistent pane evidence, Desktop always)
# A failed worktree lookup or mismatched repository identity is an error
# envelope, never `current`.
hr_planning_context_tui() {
  local issue="$1" repo_arg="$2" workspace="$3" root caller_root caller_branch wt_path
  root=$(hr_repo_root "$repo_arg") || { hr_fail herdr-tui planning-context INVALID_ARGS "cannot resolve repo root; pass --repo"; return; }
  wt_path=$(hr_git_worktree_path "$issue" "$repo_arg" 2>/dev/null) || { hr_fail herdr-tui planning-context WORKTREE_NOT_FOUND "no worktree on branch $issue for repo $root"; return; }
  wt_path=$(cd "$wt_path" 2>/dev/null && pwd -P) || { hr_fail herdr-tui planning-context WORKTREE_NOT_FOUND "worktree for branch $issue does not exist on disk"; return; }
  [[ -n "$workspace" ]] || { hr_fail herdr-tui planning-context INVALID_ARGS "--workspace is required for Herdr TUI"; return; }
  read -r caller_root caller_branch <<<"$(hr_caller_checkout)"
  if [[ "$caller_root" != "$root" ]]; then
    hr_ok herdr-tui planning-context "{\"context\":\"external\",\"worktree_path\":\"$wt_path\",\"workspace_id\":\"$workspace\",\"reason\":\"caller checkout is outside the target repository\"}"
    return
  fi
  # Canonicalize the caller path before comparison; symlinks must not fake a
  # worktree match.
  local caller_path
  caller_path=$(pwd -P)
  if [[ "$caller_path" != "$wt_path" && "$caller_path" != "$wt_path"/* || "$caller_branch" != "$issue" ]]; then
    hr_ok herdr-tui planning-context "{\"context\":\"external\",\"worktree_path\":\"$wt_path\",\"workspace_id\":\"$workspace\",\"reason\":\"caller checkout is not the verified issue worktree on branch $issue\"}"
    return
  fi
  local pane_id="${HERDR_PANE_ID:-}"
  if [[ -z "$pane_id" ]]; then
    hr_ok herdr-tui planning-context "{\"context\":\"unknown\",\"worktree_path\":\"$wt_path\",\"workspace_id\":\"$workspace\",\"reason\":\"caller checkout matches but no caller pane identity is available\"}"
    return
  fi
  local agents agent_workspace
  if ! agents=$(herdr agent list 2>&1); then
    hr_fail herdr-tui planning-context AGENT_LIST_FAILED "herdr agent list failed: $(hr_diagnostic "$agents")"; return
  fi
  agent_workspace=$(printf '%s' "$agents" | python3 -c '
import json, sys
pane = sys.argv[1]
try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)
def records(value):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        for key in ("agents", "data", "items", "results"):
            nested = records(value.get(key))
            if nested:
                return nested
        if isinstance(value.get("result"), dict):
            return records(value["result"])
    return []
for agent in records(payload):
    if isinstance(agent, dict) and agent.get("pane_id") == pane:
        ws = agent.get("workspace_id")
        if isinstance(ws, str):
            print(ws)
        break
' "$pane_id")
  if [[ "$agent_workspace" == "$workspace" ]]; then
    hr_ok herdr-tui planning-context "{\"context\":\"current\",\"worktree_path\":\"$wt_path\",\"workspace_id\":\"$workspace\",\"caller_pane_id\":\"$pane_id\",\"reason\":\"verified issue worktree checkout with matching caller pane\"}"
  else
    hr_ok herdr-tui planning-context "{\"context\":\"unknown\",\"worktree_path\":\"$wt_path\",\"workspace_id\":\"$workspace\",\"caller_pane_id\":\"$pane_id\",\"reason\":\"caller pane $pane_id is not confirmed in target workspace $workspace\"}"
  fi
}

hr_planning_context_desktop() {
  local issue="$1" repo_arg="$2" root caller_root caller_branch wt_path
  root=$(hr_repo_root "$repo_arg") || { hr_fail herdr-desktop planning-context INVALID_ARGS "cannot resolve repo root; pass --repo"; return; }
  wt_path=$(hr_git_worktree_path "$issue" "$repo_arg" 2>/dev/null) || { hr_fail herdr-desktop planning-context WORKTREE_NOT_FOUND "no worktree on branch $issue for repo $root"; return; }
  wt_path=$(cd "$wt_path" 2>/dev/null && pwd -P) || { hr_fail herdr-desktop planning-context WORKTREE_NOT_FOUND "worktree for branch $issue does not exist on disk"; return; }
  read -r caller_root caller_branch <<<"$(hr_caller_checkout)"
  if [[ "$caller_root" != "$root" ]]; then
    hr_ok herdr-desktop planning-context "{\"context\":\"external\",\"worktree_path\":\"$wt_path\",\"reason\":\"caller checkout is outside the target repository\"}"
    return
  fi
  local caller_path
  caller_path=$(pwd -P)
  if [[ "$caller_path" != "$wt_path" && "$caller_path" != "$wt_path"/* || "$caller_branch" != "$issue" ]]; then
    hr_ok herdr-desktop planning-context "{\"context\":\"external\",\"worktree_path\":\"$wt_path\",\"reason\":\"caller checkout is not the verified issue worktree on branch $issue\"}"
    return
  fi
  # A running server, a labeled terminal or a matching cwd cannot identify the
  # caller on Desktop; absent a proven caller identity, use the explicit
  # confirmation path.
  hr_ok herdr-desktop planning-context "{\"context\":\"unknown\",\"worktree_path\":\"$wt_path\",\"reason\":\"caller checkout matches but Desktop exposes no proven caller identity\"}"
}

# Tern can prove the caller from the canonical issue worktree path and branch.
hr_planning_context_tern() {
  local issue="$1" repo_arg="$2" root caller_root caller_branch wt_path caller_path
  root=$(hr_repo_root "$repo_arg") || { hr_fail tern planning-context INVALID_ARGS "cannot resolve repo root; pass --repo"; return; }
  wt_path=$(hr_git_worktree_path "$issue" "$repo_arg" 2>/dev/null) || { hr_fail tern planning-context WORKTREE_NOT_FOUND "no worktree on branch $issue for repo $root"; return; }
  wt_path=$(cd "$wt_path" 2>/dev/null && pwd -P) || { hr_fail tern planning-context WORKTREE_NOT_FOUND "worktree for branch $issue does not exist on disk"; return; }
  read -r caller_root caller_branch <<<"$(hr_caller_checkout)"
  caller_path=$(pwd -P)
  if [[ "$caller_root" != "$root" || ( "$caller_path" != "$wt_path" && "$caller_path" != "$wt_path"/* ) || "$caller_branch" != "$issue" ]]; then
    hr_ok tern planning-context "{\"context\":\"external\",\"worktree_path\":\"$wt_path\",\"reason\":\"caller checkout is not the verified issue worktree on branch $issue\"}"
    return
  fi
  hr_ok tern planning-context "{\"context\":\"current\",\"worktree_path\":\"$wt_path\",\"reason\":\"caller is in the verified issue worktree on branch $issue\"}"
}

# Prints "<pane-id>\t<agent-session>" for the first idle Pi agent that can be
# reused in a workspace (and worktree context when one is known).
hr_tui_reusable_agent() {
  local workspace="$1" worktree_path="${2:-}"
  python3 -c '
import json, os, sys

workspace, worktree = sys.argv[1], sys.argv[2]
try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

def records(value):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        for key in ("agents", "data", "items", "results"):
            nested = records(value.get(key))
            if nested:
                return nested
        if isinstance(value.get("result"), dict):
            return records(value["result"])
    return []

def in_worktree(agent):
    if not worktree:
        return True
    for key in ("cwd", "foreground_cwd"):
        value = agent.get(key)
        if isinstance(value, str) and (value == worktree or value.startswith(worktree + os.sep)):
            return True
    return False

caller = os.environ.get("HERDR_PANE_ID", "")
for agent in records(payload):
    if not isinstance(agent, dict):
        continue
    if agent.get("agent") != "pi":
        continue
    if agent.get("agent_status") not in ("idle", "done"):
        continue
    if workspace and agent.get("workspace_id") != workspace:
        continue
    if not in_worktree(agent):
        continue
    pane_id = agent.get("pane_id")
    if not isinstance(pane_id, str) or not pane_id or pane_id == caller:
        continue
    session = ""
    session_record = agent.get("agent_session")
    if isinstance(session_record, dict):
        value = session_record.get("value")
        if isinstance(value, str):
            session = value
    print(pane_id + "\t" + session)
    sys.exit(0)
' "$workspace" "$worktree_path"
}

hr_agent_start_tui() {
  local issue="$1" workspace="$2" args="$3" no_reuse="${4:-false}" panes pane_id name out reusable reuse_pane reuse_session
  local worktree split_cwd new_pane diagnostic
  local -a agent_args=()
  if [[ -n "$args" ]]; then
    eval "agent_args=($args)"
  fi
  name="issue-$(printf '%s' "$issue" | tr '[:upper:]' '[:lower:]')"
  worktree=$(hr_git_worktree_path "$issue" 2>/dev/null || true)

  # Reuse an idle Pi agent already parked in the target workspace/context.
  # Planning opts out via --no-reuse: it cannot verify an exact addressable
  # reuse target, so it always launches fresh.
  if [[ "$no_reuse" != true ]] && out=$(herdr agent list 2>&1); then
    reusable=$(printf '%s\n' "$out" | hr_tui_reusable_agent "$workspace" "$worktree")
    if [[ -n "$reusable" ]]; then
      if [[ "$reusable" == *$'\t'* ]]; then
        reuse_pane="${reusable%%$'\t'*}"
        reuse_session="${reusable#*$'\t'}"
      else
        reuse_pane="$reusable"
        reuse_session=""
      fi
      local session_json=null
      [[ -n "$reuse_session" ]] && session_json="\"$(printf '%s' "$reuse_session" | sed 's/\\/\\\\/g; s/"/\\"/g')\""
      hr_ok herdr-tui agent-start "{\"agent_name\":\"$name\",\"pane_id\":\"$reuse_pane\",\"workspace_id\":\"$workspace\",\"strategy\":\"reuse\",\"launch_strategy\":\"reuse\",\"reused\":true,\"instance_id\":\"$reuse_pane\",\"agent_session\":$session_json}"
      return
    fi
  fi

  panes=$(herdr pane list --workspace "$workspace" 2>&1) || { hr_fail herdr-tui agent-start AGENT_START_FAILED "herdr pane list failed: $(hr_diagnostic "$panes")"; return; }
  pane_id=$(printf '%s\n' "$panes" | sed -n 's/.*"pane_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)
  [[ -n "$pane_id" ]] || { hr_fail herdr-tui agent-start AGENT_START_FAILED "no pane found in workspace $workspace"; return; }

  if out=$(herdr agent start "$name" --kind pi --pane "$pane_id" -- "${agent_args[@]}" 2>&1); then
    hr_ok herdr-tui agent-start "{\"agent_name\":\"$name\",\"pane_id\":\"$pane_id\",\"workspace_id\":\"$workspace\",\"strategy\":\"launch\",\"launch_strategy\":\"launch\",\"reused\":false,\"instance_id\":\"$pane_id\"}"
    return
  fi
  diagnostic=$(hr_diagnostic "$out")

  # Only an occupied/non-shell pane justifies creating a sibling shell pane.
  if ! hr_pane_busy_diagnostic "$out"; then
    hr_fail herdr-tui agent-start AGENT_START_FAILED "herdr agent start failed: $diagnostic"; return
  fi

  split_cwd="$worktree"
  if [[ -z "$split_cwd" ]]; then
    split_cwd=$(printf '%s\n' "$panes" | sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)
  fi
  local -a split_args=(pane split --pane "$pane_id" --direction right --no-focus)
  [[ -n "$split_cwd" ]] && split_args+=(--cwd "$split_cwd")
  if ! out=$(herdr "${split_args[@]}" 2>&1); then
    hr_fail herdr-tui agent-start AGENT_START_FAILED "idle Pi reuse unavailable; pane $pane_id is busy and fallback pane split failed: $(hr_diagnostic "$out")"; return
  fi
  new_pane=$(printf '%s\n' "$out" | sed -n 's/.*"pane_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)
  [[ -n "$new_pane" ]] || { hr_fail herdr-tui agent-start AGENT_START_FAILED "idle Pi reuse unavailable; pane $pane_id is busy and pane split returned no pane id: $(hr_diagnostic "$out")"; return; }

  if ! out=$(herdr agent start "$name" --kind pi --pane "$new_pane" -- "${agent_args[@]}" 2>&1); then
    hr_fail herdr-tui agent-start AGENT_START_FAILED "pane $pane_id is busy and launch in fallback pane $new_pane failed: $(hr_diagnostic "$out")"; return
  fi
  hr_ok herdr-tui agent-start "{\"agent_name\":\"$name\",\"pane_id\":\"$new_pane\",\"workspace_id\":\"$workspace\",\"strategy\":\"fallback\",\"launch_strategy\":\"fallback\",\"reused\":false,\"instance_id\":\"$new_pane\",\"original_pane_id\":\"$pane_id\",\"new_pane\":true}"
}

hr_agent_prompt_tui() {
  local issue="$1" text="$2" name
  name="issue-$(printf '%s' "$issue" | tr '[:upper:]' '[:lower:]')"
  if ! herdr agent prompt "$name" "$text" >/dev/null 2>&1; then
    hr_fail herdr-tui agent-prompt AGENT_PROMPT_FAILED "herdr agent prompt failed"; return
  fi
  hr_ok herdr-tui agent-prompt "{\"agent_name\":\"$name\"}"
}

hr_agent_start_desktop() {
  local issue="$1" args="$2" out address
  local -a agent_args=()
  if [[ -n "$args" ]]; then
    eval "agent_args=($args)"
  fi
  if ! out=$(hc run --bg --keep --label "herdr.issue=$issue" -- "${agent_args[@]}" 2>&1); then
    hr_fail herdr-desktop agent-start AGENT_START_FAILED "hc run failed: $(hr_diagnostic "$out")"; return
  fi
  address=$(printf '%s\n' "$out" | hr_address)
  [[ -n "$address" ]] || { hr_fail herdr-desktop agent-start AGENT_START_FAILED "hc run returned no terminal address"; return; }
  hr_ok herdr-desktop agent-start "{\"terminal\":\"$address\",\"label\":\"herdr.issue=$issue\"}"
}

hr_agent_prompt_desktop() {
  local issue="$1" text="$2" out address
  out=$(hc ls --label "herdr.issue=$issue" 2>&1)
  address=$(printf '%s\n' "$out" | hr_address)
  [[ -n "$address" ]] || { hr_fail herdr-desktop agent-prompt AGENT_PROMPT_FAILED "no terminal labeled herdr.issue=$issue found via hc ls"; return; }
  if ! hc send "$address" "$text" >/dev/null 2>&1; then
    hr_fail herdr-desktop agent-prompt AGENT_PROMPT_FAILED "hc send failed"; return
  fi
  hr_ok herdr-desktop agent-prompt "{\"terminal\":\"$address\"}"
}

hr_hc_terminals() { hc ls 2>/dev/null || true; }

# Prints the addresses of live terminals whose cwd is the issue worktree path
# (or a subdirectory of it), one per line. Terminals created inside the herdr
# desktop app carry no herdr.issue label, so cwd is the only reliable match.
hr_hc_addresses_by_cwd() {
  local issue="$1" wt_path="${HR_LAST_WORKTREE_PATH:-}"
  hr_hc_terminals | python3 -c '
import json, os, sys
issue, wt_path = sys.argv[1], sys.argv[2]
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
for t in d.get("terminals", []):
    cwd = t.get("cwd", "")
    if cwd == wt_path or (wt_path and cwd.startswith(wt_path + os.sep)):
        print(t.get("address", ""))
' "$issue" "$wt_path" 2>/dev/null
}

hr_hc_addresses() {
  python3 -c '
import json, sys
try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(1)
for terminal in payload.get("terminals", []):
    address = terminal.get("address")
    if isinstance(address, str) and address:
        print(address)
'
}

hr_workspace_lookup_desktop() {
  local issue="$1" worktree_path="${2:-}" labeled all addresses cwd_addresses
  if [[ -z "$worktree_path" ]]; then
    worktree_path=$(hr_git_worktree_path "$issue" 2>/dev/null || true)
  fi
  labeled=$(hc ls --label "herdr.issue=$issue" 2>&1) || { hr_fail herdr-desktop workspace-lookup TERMINAL_LIST_FAILED "hc ls --label failed: $(hr_diagnostic "$labeled")"; return; }
  addresses=$(printf '%s' "$labeled" | hr_hc_addresses) || { hr_fail herdr-desktop workspace-lookup TERMINAL_LIST_PARSE_FAILED "could not parse labeled hc ls output"; return; }
  if [[ -n "$worktree_path" ]]; then
    all=$(hc ls 2>&1) || { hr_fail herdr-desktop workspace-lookup TERMINAL_LIST_FAILED "hc ls failed: $(hr_diagnostic "$all")"; return; }
    cwd_addresses=$(printf '%s' "$all" | python3 -c '
import json, os, sys
path = sys.argv[1]
try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(1)
for terminal in payload.get("terminals", []):
    address, cwd = terminal.get("address"), terminal.get("cwd", "")
    if isinstance(address, str) and (cwd == path or cwd.startswith(path + os.sep)):
        print(address)
' "$worktree_path") || { hr_fail herdr-desktop workspace-lookup TERMINAL_LIST_PARSE_FAILED "could not parse hc ls output"; return; }
    addresses=$(printf '%s\n%s\n' "$addresses" "$cwd_addresses" | awk 'NF && !seen[$0]++')
  fi
  if [[ -n "$addresses" ]]; then
    local terminals_json
    terminals_json=$(printf '%s\n' "$addresses" | python3 -c 'import json, sys; print(json.dumps([line.strip() for line in sys.stdin if line.strip()]))')
    hr_ok herdr-desktop workspace-lookup "{\"state\":\"found\",\"worktree_path\":$( [[ -n "$worktree_path" ]] && printf '\"%s\"' "$worktree_path" || printf null ),\"terminals\":$terminals_json}"
  else
    hr_ok herdr-desktop workspace-lookup "{\"state\":\"not_found\",\"worktree_path\":$( [[ -n "$worktree_path" ]] && printf '\"%s\"' "$worktree_path" || printf null )}"
  fi
}

hr_workspace_close_desktop() {
  local address closed=0
  (($# > 0)) || { hr_fail herdr-desktop workspace-close INVALID_ARGS "--terminal is required after a found workspace-lookup"; return; }
  for address in "$@"; do
    if hc kill "$address" >/dev/null 2>&1; then closed=$((closed + 1)); else hr_fail herdr-desktop workspace-close CLOSE_FAILED "hc kill $address failed"; return; fi
  done
  hr_ok herdr-desktop workspace-close "{\"closed\":$closed}"
}

# Worktree/branch cleanup: worktrunk when available (it reaps background
# processes and deletes merged branches safely), plain git otherwise.
hr_git_worktree_remove() {
  local issue="$1" force="${2:-false}" repo="${3:-}" root path
  root=$(hr_repo_root "$repo" 2>/dev/null || true)
  path=""
  path=$(hr_git_worktree_lookup "$issue" 2>/dev/null | sed -n 's/.*"worktree_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  if [[ -z "$path" ]]; then
    hr_ok "$HR_RUNTIME" worktree-remove "{\"removed\":0,\"note\":\"no worktree on branch $issue\"}"
    return
  fi
  if command -v wt >/dev/null 2>&1; then
    local wt_flags=()
    [[ "$force" == true ]] && wt_flags+=(--force)
    if ! out=$(wt remove "$issue" "${wt_flags[@]}" -y 2>&1); then
      hr_fail "$HR_RUNTIME" worktree-remove WORKTREE_REMOVE_FAILED "wt remove failed: $(hr_diagnostic "$out")"; return
    fi
    hr_ok "$HR_RUNTIME" worktree-remove "{\"removed\":1,\"worktree_path\":\"$path\"}"
    return
  fi
  local git_flags=()
  [[ "$force" == true ]] && git_flags+=(--force)
  if [[ -n "$root" ]]; then
    if ! out=$(git -C "$root" worktree remove "${git_flags[@]}" "$path" 2>&1); then
      hr_fail "$HR_RUNTIME" worktree-remove WORKTREE_REMOVE_FAILED "git worktree remove failed: $(hr_diagnostic "$out")"; return
    fi
  else
    if ! out=$(git worktree remove "${git_flags[@]}" "$path" 2>&1); then
      hr_fail "$HR_RUNTIME" worktree-remove WORKTREE_REMOVE_FAILED "git worktree remove failed: $(hr_diagnostic "$out")"; return
    fi
  fi
  git branch -D "$issue" >/dev/null 2>&1
  hr_ok "$HR_RUNTIME" worktree-remove "{\"removed\":1,\"worktree_path\":\"$path\"}"
}

# Prints the pane ids from `herdr pane list` output, one per line, in payload
# order. Exits 1 when the payload cannot be parsed so callers fail typed instead
# of mistaking a broken payload for an empty workspace.
hr_herdr_pane_ids() {
  python3 -c '
import json, sys

raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payloads = [json.loads(raw)]
except json.JSONDecodeError:
    try:
        payloads = [json.loads(line) for line in raw.splitlines() if line.strip()]
    except json.JSONDecodeError:
        sys.exit(1)

seen = set()

def collect(value):
    if isinstance(value, list):
        for item in value:
            collect(item)
    elif isinstance(value, dict):
        pane_id = value.get("pane_id")
        if isinstance(pane_id, str) and pane_id:
            if pane_id not in seen:
                seen.add(pane_id)
                print(pane_id)
            return
        for item in value.values():
            collect(item)

for payload in payloads:
    collect(payload)
'
}

# Extracts the stub tab id from `herdr workspace get` output. The documented
# response shape nests it at .result.workspace.active_tab_id; a flat
# "active_tab_id" field is accepted as a fallback. Empty output means the tab id
# could not be determined and the caller skips the stub-tab close.
hr_herdr_active_tab_id_from_response() {
  printf '%s' "$1" | python3 -c '
import json, sys

raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payload = json.loads(raw.splitlines()[0])
    except Exception:
        sys.exit(0)

for path in (("result", "workspace", "active_tab_id"), ("result", "active_tab_id"), ("workspace", "active_tab_id"), ("active_tab_id",)):
    value = payload
    for key in path:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            value = None
            break
    if isinstance(value, str) and value:
        print(value)
        sys.exit(0)

def search(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "active_tab_id" and isinstance(item, str) and item:
                print(item)
                sys.exit(0)
            search(item)
    elif isinstance(value, list):
        for item in value:
            search(item)

search(payload)
'
}

# Git half of a worktree rename: branch rename then worktree move, both from the
# repository root. Nothing is rolled back; every failure names its stage in
# error.message and reports the redacted diagnostic.
hr_git_worktree_rename() {
  local runtime="$1" root="$2" old_key="$3" new_key="$4" old_path="$5" new_path="$6" out
  if ! out=$(git -C "$root" branch -m "$old_key" "$new_key" 2>&1); then
    hr_fail "$runtime" worktree-rename WORKTREE_RENAME_FAILED "stage=git-branch: git branch -m $old_key $new_key failed: $(hr_diagnostic "$out")"
    return 1
  fi
  if ! out=$(git -C "$root" worktree move "$old_path" "$new_path" 2>&1); then
    hr_fail "$runtime" worktree-rename WORKTREE_RENAME_FAILED "stage=git-move: git worktree move $old_path $new_path failed: $(hr_diagnostic "$out")"
    return 1
  fi
}

hr_worktree_rename_tui() {
  local old_key="$1" new_key="$2" repo_arg="${3:-}" focus="${4:-false}"
  local root old_path new_path workspaces parent old_workspace parser_output parser_status
  local panes pane_output pane_id out new_workspace stub_tab panes_moved=0 stub_tab_closed=false previous_workspace=null
  local -a pane_ids=() open_args=()
  root=$(hr_repo_root "$repo_arg" 2>/dev/null) || { hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "cannot resolve repo root; pass --repo"; return; }
  old_path=$(hr_git_worktree_path "$old_key" "$repo_arg" 2>/dev/null) || { hr_fail herdr-tui worktree-rename WORKTREE_NOT_FOUND "no worktree on branch $old_key"; return; }
  new_path="$(dirname "$old_path")/$new_key"
  if [[ -e "$new_path" ]]; then
    hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=destination-exists: destination worktree path $new_path already exists"
    return
  fi

  # Both identity lookups happen before any mutation. The workspace list is
  # parsed once; an unparseable list is a typed failure, not an absent workspace.
  workspaces=$(herdr workspace list 2>&1) || { hr_fail herdr-tui worktree-rename WORKSPACE_LIST_FAILED "herdr workspace list failed: $(hr_diagnostic "$workspaces")"; return; }
  parser_output=$(printf '%s' "$workspaces" | hr_herdr_workspace_id_for_path "$old_path" 2>&1)
  parser_status=$?
  if (( parser_status != 0 )); then
    hr_fail herdr-tui worktree-rename WORKSPACE_LIST_PARSE_FAILED "could not parse herdr workspace list output: $(hr_diagnostic "$parser_output")"
    return
  fi
  old_workspace="$parser_output"
  parent=$(printf '%s' "$workspaces" | hr_herdr_repo_workspace_id_for_root "$root")
  if [[ -z "$parent" ]]; then
    hr_fail herdr-tui worktree-rename REPO_WORKSPACE_NOT_FOUND "no Herdr workspace hosts repository $root; open the repository workspace in Herdr first so the renamed worktree can be grouped under it"
    return
  fi

  if [[ -n "$old_workspace" ]]; then
    panes=$(herdr pane list --workspace "$old_workspace" 2>&1) || { hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=pane-list: herdr pane list failed: $(hr_diagnostic "$panes")"; return; }
    if ! pane_output=$(printf '%s' "$panes" | hr_herdr_pane_ids 2>&1); then
      hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=pane-list: could not parse herdr pane list output: $(hr_diagnostic "$pane_output")"
      return
    fi
    while IFS= read -r pane_id; do
      [[ -n "$pane_id" ]] && pane_ids+=("$pane_id")
    done <<<"$pane_output"
  fi

  hr_git_worktree_rename herdr-tui "$root" "$old_key" "$new_key" "$old_path" "$new_path" || return

  open_args=(worktree open --workspace "$parent" --path "$new_path" --label "$new_key")
  [[ "$focus" == false ]] && open_args+=(--no-focus)
  if ! out=$(herdr "${open_args[@]}" 2>&1); then
    hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=workspace-open: herdr worktree open failed: $(hr_diagnostic "$out")"
    return
  fi
  new_workspace=$(hr_herdr_workspace_id_from_response "$out")
  if [[ -z "$new_workspace" ]]; then
    hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=workspace-open: herdr worktree response contained no workspace id: $(hr_diagnostic "$out")"
    return
  fi
  if ! out=$(herdr workspace get "$new_workspace" 2>&1); then
    hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=workspace-open: herdr workspace get $new_workspace failed: $(hr_diagnostic "$out")"
    return
  fi
  stub_tab=$(hr_herdr_active_tab_id_from_response "$out")

  if (( ${#pane_ids[@]} > 0 )); then
    for pane_id in "${pane_ids[@]}"; do
      if ! out=$(herdr pane move "$pane_id" --new-tab --workspace "$new_workspace" 2>&1); then
        hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=pane-move: herdr pane move $pane_id failed: $(hr_diagnostic "$out")"
        return
      fi
      panes_moved=$((panes_moved + 1))
    done
  fi

  if [[ -n "$stub_tab" ]] && (( panes_moved > 0 )); then
    if ! out=$(herdr tab close "$stub_tab" 2>&1); then
      hr_fail herdr-tui worktree-rename WORKTREE_RENAME_FAILED "stage=stub-tab-close: herdr tab close $stub_tab failed: $(hr_diagnostic "$out")"
      return
    fi
    stub_tab_closed=true
  fi

  if [[ -n "$old_workspace" ]]; then
    if ! out=$(herdr workspace close "$old_workspace" 2>&1); then
      hr_fail herdr-tui worktree-rename CLOSE_FAILED "stage=old-workspace-close: herdr workspace close $old_workspace failed: $(hr_diagnostic "$out")"
      return
    fi
    previous_workspace="\"$old_workspace\""
  fi

  hr_ok herdr-tui worktree-rename "{\"worktree_path\":\"$new_path\",\"branch\":\"$new_key\",\"previous_worktree_path\":\"$old_path\",\"previous_branch\":\"$old_key\",\"workspace_id\":\"$new_workspace\",\"previous_workspace_id\":$previous_workspace,\"parent_workspace_id\":\"$parent\",\"panes_moved\":$panes_moved,\"stub_tab_closed\":$stub_tab_closed,\"host_relink\":\"done\"}"
}

hr_worktree_rename_tern() {
  local old_key="$1" new_key="$2" repo_arg="${3:-}" root old_path new_path
  root=$(hr_repo_root "$repo_arg" 2>/dev/null) || { hr_fail tern worktree-rename WORKTREE_RENAME_FAILED "cannot resolve repo root; pass --repo"; return; }
  old_path=$(hr_git_worktree_path "$old_key" "$repo_arg" 2>/dev/null) || { hr_fail tern worktree-rename WORKTREE_NOT_FOUND "no worktree on branch $old_key"; return; }
  new_path="$(dirname "$old_path")/$new_key"
  if [[ -e "$new_path" ]]; then
    hr_fail tern worktree-rename WORKTREE_RENAME_FAILED "stage=destination-exists: destination worktree path $new_path already exists"
    return
  fi
  hr_git_worktree_rename tern "$root" "$old_key" "$new_key" "$old_path" "$new_path" || return
  hr_ok tern worktree-rename "{\"worktree_path\":\"$new_path\",\"branch\":\"$new_key\",\"previous_worktree_path\":\"$old_path\",\"previous_branch\":\"$old_key\",\"workspace_id\":null,\"previous_workspace_id\":null,\"panes_moved\":0,\"host_relink\":\"unsupported\"}"
}

hr_worktree_rename_desktop() {
  hr_fail herdr-desktop worktree-rename RUNTIME_UNSUPPORTED "renaming a worktree is not supported on herdr-desktop; rename the branch and move the worktree by hand with git branch -m and git worktree move"
}

# Recognises host diagnostics that mean the requested workspace does not exist.
hr_workspace_not_found_diagnostic() {
  printf '%s' "$1" | grep -Eqi 'not[ _-]?found|unknown workspace|no such workspace'
}

# Prints the `found` data envelope for `herdr workspace get` output, or nothing
# when the payload carries no workspace record. Exits 1 on unparseable output so
# callers fail typed instead of mistaking a broken payload for an absent
# workspace.
hr_herdr_workspace_get_data() {
  python3 -c '
import json, sys

raw = sys.stdin.read().strip()
if not raw:
    sys.exit(1)
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    try:
        payload = json.loads(raw.splitlines()[0])
    except Exception:
        sys.exit(1)

workspace = None
for path in (("result", "workspace"), ("workspace",), ("result",), ()):
    value = payload
    for key in path:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            value = None
            break
    if isinstance(value, dict) and isinstance(value.get("workspace_id"), str) and value["workspace_id"]:
        workspace = value
        break

if workspace is None:
    sys.exit(0)

worktree = workspace.get("worktree")
if not isinstance(worktree, dict):
    worktree = {}
label = workspace.get("label")
if not isinstance(label, str):
    label = ""
checkout_path = worktree.get("checkout_path")
if not isinstance(checkout_path, str):
    checkout_path = workspace.get("checkout_path")
if not isinstance(checkout_path, str):
    checkout_path = None

print(json.dumps({
    "state": "found",
    "workspace_id": workspace["workspace_id"],
    "label": label,
    "checkout_path": checkout_path,
}, separators=(",", ":")))
'
}

# Host workspace read. `not_found` is a successful lifecycle state; any other
# command or parse failure is a typed error envelope so callers cannot mistake
# it for absence. The stored label is not trusted: it is read back from Herdr.
hr_workspace_get_tui() {
  local workspace_id="$1" out data parser_status
  if ! out=$(herdr workspace get "$workspace_id" 2>&1); then
    if hr_workspace_not_found_diagnostic "$out"; then
      hr_ok herdr-tui workspace-get "{\"state\":\"not_found\",\"workspace_id\":$(hr_json_value "$workspace_id")}"
      return
    fi
    hr_fail herdr-tui workspace-get WORKSPACE_GET_FAILED "herdr workspace get $workspace_id failed: $(hr_diagnostic "$out")"
    return
  fi
  data=$(printf '%s' "$out" | hr_herdr_workspace_get_data 2>/dev/null)
  parser_status=$?
  if (( parser_status != 0 )); then
    if hr_workspace_not_found_diagnostic "$out"; then
      hr_ok herdr-tui workspace-get "{\"state\":\"not_found\",\"workspace_id\":$(hr_json_value "$workspace_id")}"
      return
    fi
    hr_fail herdr-tui workspace-get WORKSPACE_GET_FAILED "could not parse herdr workspace get output: $(hr_diagnostic "$out")"
    return
  fi
  if [[ -z "$data" ]]; then
    if hr_workspace_not_found_diagnostic "$out"; then
      hr_ok herdr-tui workspace-get "{\"state\":\"not_found\",\"workspace_id\":$(hr_json_value "$workspace_id")}"
      return
    fi
    hr_fail herdr-tui workspace-get WORKSPACE_GET_FAILED "herdr workspace get returned no workspace record: $(hr_diagnostic "$out")"
    return
  fi
  hr_ok herdr-tui workspace-get "$data"
}

hr_workspace_rename_tui() {
  local workspace_id="$1" label="$2" out
  if ! out=$(herdr workspace rename "$workspace_id" "$label" 2>&1); then
    hr_fail herdr-tui workspace-rename WORKSPACE_RENAME_FAILED "herdr workspace rename $workspace_id failed: $(hr_diagnostic "$out")"
    return
  fi
  hr_ok herdr-tui workspace-rename "{\"renamed\":1,\"workspace_id\":$(hr_json_value "$workspace_id"),\"label\":$(hr_json_value "$label")}"
}

hr_run() {
  local op="$1"; shift
  local issue="" text="" args="" workspace="" base="" repo="" focus="" force="" worktree_path="" no_reuse=false workspace_id="" label="" from_key="" to_key=""
  local -a terminals=()
  while (($#)); do
    case "$1" in
      --issue) issue="$2"; shift 2 ;;
      --from) from_key="$2"; shift 2 ;;
      --to) to_key="$2"; shift 2 ;;
      --text) text="$2"; shift 2 ;;
      --args) args="$2"; shift 2 ;;
      --workspace) workspace="$2"; shift 2 ;;
      --base) base="$2"; shift 2 ;;
      --repo) repo="$2"; shift 2 ;;
      --focus) focus="$2"; shift 2 ;;
      --worktree-path) worktree_path="$2"; shift 2 ;;
      --workspace-id) workspace_id="$2"; shift 2 ;;
      --label) label="$2"; shift 2 ;;
      --terminal) terminals+=("$2"); shift 2 ;;
      --force) force=true; shift ;;
      --no-reuse) no_reuse=true; shift ;;
      *) hr_fail unknown "$op" INVALID_ARGS "unknown option $1"; return ;;
    esac
  done
  local runtime detect_status
  hr_detect_runtime >/dev/null
  detect_status=$?
  runtime="$HR_RUNTIME"
  if (( detect_status != 0 )) || [[ "$runtime" == unknown ]]; then hr_fail unknown "$op" DETECT_FAILED "$HR_DETECT_ERROR"; return; fi
  case "$op" in
    detect) hr_ok "$runtime" detect "{\"runtime\":\"$runtime\"}" ;;
    agent-start)
      local -a missing=()
      [[ -n "$issue" ]] || missing+=(--issue)
      [[ -n "$args" ]] || missing+=(--args)
      [[ "$runtime" != herdr-tui || -n "$workspace" ]] || missing+=(--workspace)
      ((${#missing[@]} == 0)) || { hr_fail "$runtime" "$op" INVALID_ARGS "missing required arguments: ${missing[*]}"; return; }
      case "$runtime" in herdr-desktop) hr_agent_start_desktop "$issue" "$args" ;; herdr-tui) hr_agent_start_tui "$issue" "$workspace" "$args" "$no_reuse" ;; tern) hr_fail tern agent-start RUNTIME_UNSUPPORTED "Tern agent launch is not supported by host-runtime" ;; esac ;;
    agent-prompt)
      [[ -n "$issue" && -n "$text" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue and --text are required"; return; }
      case "$runtime" in herdr-desktop) hr_agent_prompt_desktop "$issue" "$text" ;; herdr-tui) hr_agent_prompt_tui "$issue" "$text" ;; tern) hr_fail tern agent-prompt RUNTIME_UNSUPPORTED "Tern agent prompt is not supported by host-runtime" ;; esac ;;
    worktree-create)
      [[ -n "$issue" && -n "$base" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue and --base are required"; return; }
      case "$runtime" in herdr-tui) hr_worktree_create_tui "$issue" "$base" "$repo" "${focus:-false}" ;; herdr-desktop|tern) hr_git_worktree_create "$issue" "$base" "$repo" ;; esac ;;
    worktree-lookup)
      [[ -n "$issue" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue is required"; return; }
      case "$runtime" in herdr-tui) hr_worktree_lookup_tui "$issue" "$repo" ;; herdr-desktop|tern) hr_git_worktree_lookup "$issue" "$repo" ;; esac ;;
    worktree-rename)
      local -a wr_missing=()
      [[ -n "$from_key" ]] || wr_missing+=(--from)
      [[ -n "$to_key" ]] || wr_missing+=(--to)
      ((${#wr_missing[@]} == 0)) || { hr_fail "$runtime" "$op" INVALID_ARGS "missing required arguments: ${wr_missing[*]}"; return; }
      case "$runtime" in
        herdr-tui) hr_worktree_rename_tui "$from_key" "$to_key" "$repo" "${focus:-false}" ;;
        herdr-desktop) hr_worktree_rename_desktop ;;
        tern) hr_worktree_rename_tern "$from_key" "$to_key" "$repo" ;;
      esac ;;
    worktree-remove)
      [[ -n "$issue" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue is required"; return; }
      case "$runtime" in
        herdr-tui) hr_fail herdr-tui worktree-remove RUNTIME_UNSUPPORTED "close the Herdr workspace instead; use wt remove / git worktree remove directly" ;;
        herdr-desktop|tern)
          HR_LAST_WORKTREE_PATH=$(hr_git_worktree_path "$issue" "$repo" 2>/dev/null || true)
          export HR_LAST_WORKTREE_PATH
          hr_git_worktree_remove "$issue" "${force:-false}" "$repo" ;;
      esac ;;
    workspace-lookup)
      [[ -n "$issue" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue is required"; return; }
      case "$runtime" in
        herdr-tui) hr_workspace_lookup_tui "$issue" "$worktree_path" ;;
        herdr-desktop) hr_workspace_lookup_desktop "$issue" "$worktree_path" ;;
        tern) hr_fail tern workspace-lookup RUNTIME_UNSUPPORTED "Tern does not expose managed workspace lookup" ;;
      esac ;;
    planning-context)
      local -a pc_missing=()
      [[ -n "$issue" ]] || pc_missing+=(--issue)
      [[ -n "$repo" ]] || pc_missing+=(--repo)
      [[ "$runtime" != herdr-tui || -n "$workspace" ]] || pc_missing+=(--workspace)
      ((${#pc_missing[@]} == 0)) || { hr_fail "$runtime" "$op" INVALID_ARGS "missing required arguments: ${pc_missing[*]}"; return; }
      case "$runtime" in
        herdr-tui) hr_planning_context_tui "$issue" "$repo" "$workspace" ;;
        herdr-desktop) hr_planning_context_desktop "$issue" "$repo" ;;
        tern) hr_planning_context_tern "$issue" "$repo" ;;
      esac ;;
    workspace-close)
      [[ -n "$issue" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--issue is required"; return; }
      case "$runtime" in
        herdr-desktop) hr_workspace_close_desktop "${terminals[@]}" ;;
        tern) hr_fail tern workspace-close RUNTIME_UNSUPPORTED "Tern does not expose managed workspace close" ;;
        herdr-tui) hr_workspace_close_tui "$workspace_id" ;;
      esac ;;
    workspace-get)
      [[ -n "$workspace_id" ]] || { hr_fail "$runtime" "$op" INVALID_ARGS "--workspace-id is required"; return; }
      case "$runtime" in
        herdr-tui) hr_workspace_get_tui "$workspace_id" ;;
        herdr-desktop) hr_fail herdr-desktop workspace-get RUNTIME_UNSUPPORTED "reading a host workspace is not supported on herdr-desktop; inspect workspaces in the Herdr app" ;;
        tern) hr_fail tern workspace-get RUNTIME_UNSUPPORTED "Tern does not expose managed workspace lookup" ;;
      esac ;;
    workspace-rename)
      local -a ws_missing=()
      [[ -n "$workspace_id" ]] || ws_missing+=(--workspace-id)
      [[ -n "$label" ]] || ws_missing+=(--label)
      ((${#ws_missing[@]} == 0)) || { hr_fail "$runtime" "$op" INVALID_ARGS "missing required arguments: ${ws_missing[*]}"; return; }
      case "$runtime" in
        herdr-tui) hr_workspace_rename_tui "$workspace_id" "$label" ;;
        herdr-desktop) hr_fail herdr-desktop workspace-rename RUNTIME_UNSUPPORTED "renaming a host workspace is not supported on herdr-desktop; rename the workspace in the Herdr app" ;;
        tern) hr_fail tern workspace-rename RUNTIME_UNSUPPORTED "Tern does not expose managed workspace rename" ;;
      esac ;;
    *) hr_fail "$runtime" "$op" INVALID_ARGS "unknown operation '$op'" ;;
  esac
}
