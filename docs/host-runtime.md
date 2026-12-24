# Host Runtime Adapter Contract

`skills/kp-issue/lib/host-runtime.sh` is the single integration boundary between
the `kp-issue-*` skills and the host (terminal multiplexer / desktop app) they
run inside. Skills never invoke host binaries directly; they call the
`skills/kp-issue/lib/host-runtime` CLI (or source the library) and act only on the
normalized JSON envelope it returns.

This document is the contract a new host adapter must satisfy, and the
procedure for adding one.

## Runtime detection

`host-runtime detect` resolves exactly one runtime id, in this order:

| Order | Signals | Result |
|---|---|---|
| 1 | `HERDR_ENV=1` or `HERDR_ENV=true`, **and** `herdr` on PATH | `herdr-tui` |
| 2 | a TUI environment marker but no `herdr` on PATH | `unknown` (error) |
| 3 | `herdr-app` on PATH **and** `hc` on PATH **and** `hc server status` succeeds | `herdr-desktop` |
| 4 | `herdr-app` present but `hc` missing or `hc server status` fails | `unknown` (error) |
| 5 | no host signals | `outside` |

Rules that are part of the contract:

- Detection uses only environment variables and binary probes. It never
  inspects UI state, workspace lists, or sidebar ordering.
- An ambiguous state (`unknown`) is an error outcome with code
  `DETECT_FAILED` and a human-readable message. It is **never** a fallback to
  another runtime's command path.
- `outside` is a valid runtime: worktree operations run through plain git,
  and host-agent operations are refused (see the capabilities matrix).

## The envelope contract

Every invocation prints exactly one JSON line on stdout:

```json
{ "ok": true,  "runtime": "herdr-tui", "op": "worktree-create",
  "data": { "worktree_path": "...", "workspace_id": "w1" } }
```

```json
{ "ok": false, "runtime": "outside", "op": "agent-start",
  "error": { "code": "NO_HOST_AGENT", "message": "..." } }
```

- Success: key set is exactly `ok`, `runtime`, `op`, `data`.
- Failure: key set is exactly `ok`, `runtime`, `op`, `error`; `error` has
  exactly `code` and `message`.
- Exit code is `0` on success, `1` on failure. stderr is for human-facing
  progress only.

## Operations and command mappings

When [worktrunk](https://github.com/bgp/worktrunk) (`wt`) is on PATH, the
git-native worktree create/lookup/remove paths go through `wt switch --create`
/ `wt list --branches --format json` / `wt remove` instead (wt's own path
template wins), falling back to plain git when wt fails.

| Op | herdr-tui | herdr-desktop | outside |
|---|---|---|---|
| `worktree-create --issue K --base B [--repo R] [--focus true\|false]` (TUI) | resolve the parent repo workspace from `herdr workspace list` (workspace whose `worktree.repo_root`/`checkout_path` is the repo root, `is_linked_worktree` false); missing parent → `REPO_WORKSPACE_NOT_FOUND`. New checkout: `herdr worktree create --workspace <parent> --branch K --base B --label K --path <root>/<repo>/K [--no-focus]` (Herdr creates the git worktree). Existing checkout: `herdr worktree open --workspace <parent> --path <path> --label K [--no-focus]`. Workspace id parsed from `.result.workspace.workspace_id` (flat fallbacks accepted) | git-native: `git worktree add <root>/<repo>/K -b K B` | git-native (same as desktop) |
| `worktree-lookup --issue K [--repo R]` | `herdr workspace list` matched against `git worktree list --porcelain` by checkout path | `git worktree list --porcelain` | `git worktree list --porcelain` |
| `worktree-remove --issue K [--force]` | **refused** (`RUNTIME_UNSUPPORTED`) — close the Herdr workspace instead | `wt remove K` or `git worktree remove [+ --force]` + `git branch -D K` | same as desktop |
| `agent-start --issue K --workspace W --args "..."` (TUI) / `--args "..."` (desktop) | reuse: `herdr agent list` finds an idle/done Pi agent in workspace W (and the issue worktree when resolvable) → return its pane as `instance_id`; launch: `herdr pane list --workspace W` then `herdr agent start issue-<lowercased K> --kind pi --pane <pane-id> -- <args>`; fallback on `agent_pane_busy` / "not an available shell": `herdr pane split --pane <busy-pane> --direction right [--cwd <worktree>] --no-focus` then launch in the returned pane | `hc run --bg --keep --label herdr.issue=K -- <args>` | refused (`NO_HOST_AGENT`) |
| `agent-start ... --no-reuse` (any host) | skip the idle-agent reuse scan entirely and launch fresh (fallback still applies to the fresh launch) | no effect (desktop never reuses) | refused (`NO_HOST_AGENT`) |
| `planning-context --issue K --repo R --workspace W` (TUI) / `--repo R` (desktop) | classify the caller: verified issue-worktree checkout + `HERDR_PANE_ID` matched to an agent in workspace W → `current`; checkout verifiably outside the issue worktree (other path, other repo, wrong branch) → `external`; matching checkout without provable caller identity (no pane id, or pane not confirmed in W) → `unknown` | matching checkout always classifies `unknown` (Desktop exposes no proven caller identity); any other checkout → `external` | `external` (outside host has no managed planning context) |
| `agent-prompt --issue K --text "..."` | `herdr agent prompt issue-<lowercased K> "<text>"` | `hc send <terminal> <text>`; terminal resolved via `hc ls --label herdr.issue=K` | refused (`NO_HOST_AGENT`) |
| `workspace-close --issue K [--worktree-path P]` | resolve workspace id (same lookup as `worktree-lookup`), then `herdr workspace close <id>` | `hc kill` every live terminal labeled `herdr.issue=K`, plus every live terminal whose cwd is `P` (or inside it) — desktop-app terminals carry no `herdr.issue` label, so `--worktree-path` (resolved at pre-flight, before the worktree is removed) is the reliable match | no-op success (`closed: 0`) |
| `worktree-rename --from <old-key> --to <new-key> [--repo R] [--focus true\|false]` | resolve `<old-path>` for branch `<old-key>` (missing → `WORKTREE_NOT_FOUND`), refuse an existing `<dirname(old-path)>/<new-key>` (`WORKTREE_RENAME_FAILED`, `stage=destination-exists`) and a missing parent repo workspace (`REPO_WORKSPACE_NOT_FOUND`) before any mutation; snapshot the old workspace's panes (`herdr pane list --workspace <old-ws>`); `git branch -m <old> <new>` then `git worktree move <old-path> <new-path>` from the repo root; `herdr worktree open --workspace <parent> --path <new-path> --label <new-key> [--no-focus]`; `herdr pane move <pane-id> --new-tab --workspace <new-ws>` per old pane; `herdr tab close <stub-tab>`; `herdr workspace close <old-ws>` | **refused** (`RUNTIME_UNSUPPORTED`) before any mutation — rename the branch and move the worktree by hand with `git branch -m` / `git worktree move` | git-only: resolve `<old-path>` (missing → `WORKTREE_NOT_FOUND`), refuse an existing destination (`stage=destination-exists`), then `git branch -m <old> <new>` and `git worktree move <old-path> <new-path>`; reports `host_relink: "unsupported"` |
| `workspace-get --workspace-id <W>` | `herdr workspace get <W>`: parse `result.workspace.{workspace_id,label,worktree.checkout_path}` → `{state:"found", workspace_id, label, checkout_path}`; an absent workspace is a successful `{state:"not_found", workspace_id}`; any other command or parse failure → `WORKSPACE_GET_FAILED` | **refused** (`RUNTIME_UNSUPPORTED`) — inspect workspaces in the Herdr app | `{state:"unsupported", reason:"outside host"}` |
| `workspace-rename --workspace-id <W> --label <L>` | `herdr workspace rename <W> <L>` → `{renamed:1, workspace_id, label}`; failure → `WORKSPACE_RENAME_FAILED` | **refused** (`RUNTIME_UNSUPPORTED`) — rename the workspace in the Herdr app | no-op success (`renamed: 0`, nothing to rename) |

`<root>` is `$HR_WORKTREE_ROOT` (default `~/projects/worktrees`). `<repo>` is
the leaf name of `--repo` when given, otherwise the parent of the git common
dir. `detect` works on every runtime.

### Agent launch strategies

TUI `agent-start` resolves one of three strategies and records it in the
success payload together with the concrete `instance_id` (the pane hosting the
active agent):

| Strategy | When | Payload evidence |
|---|---|---|
| `reuse` | an idle or done `pi` agent already exists in workspace W (and the issue worktree path when resolvable) | `strategy: "reuse"`, `reused: true`, `agent_session` when reported by `herdr agent list`; `herdr agent start` is not called |
| `launch` | no reusable agent exists and the first workspace pane accepts the launch | `strategy: "launch"`, `pane_id` = `instance_id` |
| `fallback` | the first launch fails with `agent_pane_busy` / "not an available shell" and a no-focus sibling pane can be split | `strategy: "fallback"`, `original_pane_id`, new `pane_id` = `instance_id` |

A failed `herdr agent list` only disables reuse. Non-pane launch failures keep
the single-attempt path; they never create a second pane.

## Capabilities matrix

| Op | herdr-tui | herdr-desktop | outside |
|---|---|---|---|
| detect | ✅ | ✅ | ✅ |
| worktree-create | ✅ (via herdr) | ✅ (git/wt) | ✅ (git/wt) |
| worktree-lookup | ✅ (+ workspace id) | ✅ | ✅ |
| worktree-remove | ❌ `RUNTIME_UNSUPPORTED` | ✅ | ✅ |
| agent-start | ✅ | ✅ | ❌ `NO_HOST_AGENT` |
| agent-prompt | ✅ | ✅ | ❌ `NO_HOST_AGENT` |
| workspace-close | ✅ | ✅ | ✅ no-op |
| planning-context | ✅ | ✅ | ✅ (`external`) |
| worktree-rename | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ✅ |
| workspace-get | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ✅ no-op |
| workspace-rename | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ✅ no-op |

Explicit refusals are part of the contract, not gaps: a caller that cannot do
something gets a typed error envelope it can report, instead of a silent skip
or a wrong-host command.

## Error codes

| Code | Meaning | Caller guidance |
|---|---|---|
| `DETECT_FAILED` | host signals are contradictory or incomplete | stop and report the message; never fall back to another host's commands |
| `INVALID_ARGS` | unknown op, unknown option, or a required option is missing | fix the invocation |
| `NO_HOST_AGENT` | host-agent op outside a managed host | run the git-native flow inline; report that no agent could be launched |
| `RUNTIME_UNSUPPORTED` | this runtime deliberately does not implement the op | report it and use the documented alternative |
| `WORKTREE_CREATE_FAILED` | `git worktree add` / `wt switch` / `herdr worktree create` failed | report the embedded message; the worktree HARD RULE means you stop, not fall back to the main checkout |
| `WORKTREE_NOT_FOUND` | no worktree exists on the issue branch | treat per skill context (create one, or report as already removed) |
| `REPO_WORKSPACE_NOT_FOUND` | no Herdr workspace hosts the parent repository, so the issue worktree cannot be grouped under it (`herdr workspace create` would create a detached top-level workspace) | open the repository workspace in Herdr first, then retry |
| `WORKTREE_REMOVE_FAILED` | removal failed | report; do not retry blindly |
| `AGENT_START_FAILED` | pane lookup, reuse/fallback resolution, or agent launch failed | report the embedded stage and diagnostic; do not retry blindly |
| `AGENT_PROMPT_FAILED` | prompt delivery failed | report; do not retry blindly |
| `AGENT_LIST_FAILED` | `herdr agent list` failed during a `planning-context` lookup | report; do not guess the caller context |
| `CLOSE_FAILED` | workspace close failed | report; git cleanup continues |
| `WORKTREE_RENAME_FAILED` | worktree-only rename failed at a named stage (`git branch -m`, `git worktree move`, or a host relink step) | report the embedded stage and diagnostic; nothing is rolled back, so inspect the current branch and worktree state before retrying |
| `WORKSPACE_GET_FAILED` | `herdr workspace get` failed or returned an unparseable payload | report; never mistake this for an absent workspace |
| `WORKSPACE_RENAME_FAILED` | `herdr workspace rename` failed | report; re-read the label instead of retrying blindly |

## Safety invariants

- **Issue-key isolation.** Worktrees are created at
  `<root>/<repo>/<issue-key>` on a branch named exactly `<issue-key>` (e.g.
  `KP-7`, never the bare prefix `KP`). Herdr workspaces are labeled with the
  same key; Desktop terminals are labeled `herdr.issue=<key>` so cleanup is
  deterministic and scoped.
- **No focus stealing by default.** TUI worktree creation passes
  `--no-focus` unless `--focus true` is given; Desktop launches use
  `--bg --keep`.
- **Cleanup independence.** Git worktree/branch cleanup is a plain-git
  concern and is never gated on host detection. Host cleanup
  (`workspace-close`) is best-effort: its failure envelope is reported but
  does not stop git cleanup.
- **No blind retries.** Every host command's output is captured; failures
  become one envelope. Nothing is retried automatically.
- **Diagnostics are preserved.** Underlying command output embedded in a
  failure envelope passes through `hr_diagnostic`: credential-shaped lines are
  redacted (`[REDACTED SENSITIVE DIAGNOSTIC]`) and output is bounded (≈512
  chars, `…[truncated]` suffix), so error messages stay actionable without
  leaking secrets or flooding the caller. The shared adapter defines the helper
  once for every caller; a caller that references it without that shared
  definition is a defect.
- **Planning entry never launches on unproven identity.** `planning-context`
  reports evidence (`current` / `external` / `unknown`) plus the verified
  worktree path and a reason; the planning skill owns the decision. A failed
  lookup or mismatched repository identity is an error envelope, never
  `current`, and launch failures never advance issue status. Planning launches
  pass `--no-reuse` until an adapter can return an exact addressable reuse
  target with a confirmed delivery result.
- **No inference.** The base branch is always caller-supplied; IDs (pane,
  workspace, terminal) are always read from command output, never assumed.
- **Repo workspace grouping.** TUI worktree workspaces are created/opened
  with `herdr worktree create`/`worktree open` under the parent repository's
  workspace id; the adapter never falls back to `herdr workspace create`,
  which would detach the worktree from its repo group. Response ids are
  parsed from Herdr's documented shape (`.result.workspace.workspace_id`).
- **Stage-named failures.** A compound rename that fails mid-sequence reports
  the failure stage in `error.message` as `stage=<name>:` followed by the
  redacted diagnostic, and never retries automatically; nothing is rolled
  back. The emitted stages are `destination-exists` and `pane-list` (both
  decided before any mutation), `git-branch`, `git-move`, `workspace-open`,
  `pane-move`, `stub-tab-close` (all under `WORKTREE_RENAME_FAILED`), and
  `old-workspace-close` (carries code `CLOSE_FAILED`, because the git rename
  has already landed at that point).

## Adding a new host runtime

Extension is adapter-shaped: add a runtime id and its adapter functions; do
not branch inside an existing adapter's functions (an `if` on the new host
inside `hr_agent_start_tui` is a design smell — the dispatch in `hr_run` is
the only place runtime ids are selected per op).

1. **Choose the runtime id** (e.g. `acme-term`). It becomes the value of
   `runtime` in every envelope and the suffix of every adapter function.
2. **Add detection** in `hr_detect_runtime`: decide which signal(s) identify
   the host (env var, binary, reachability probe). Keep the ordering rules:
   first unambiguous match wins; an ambiguous state must set
   `HR_DETECT_ERROR` and return `unknown` with exit 1, never fall through.
3. **Implement the adapters**: for each op the host supports, add
   `hr_<op>_<runtime>` (e.g. `hr_worktree_create_acme_term`). Contract for
   each function:
   - print a success envelope via `hr_ok <runtime> <op> '<data-json>'`, or
     fail via `hr_fail <runtime> <op> <ERROR_CODE> "<message>"` (returns 1);
   - capture all host-command output; parse IDs from the host's own output,
     never assume them;
   - refuse unsupported ops with `NO_HOST_AGENT` (agent ops) or
     `RUNTIME_UNSUPPORTED` (everything else) instead of skipping.
4. **Wire the dispatch** in `hr_run`: add `<runtime>` to each op's `case`
   arm with the required argument validation. Ops the host does not support
   get an arm that fails with `RUNTIME_UNSUPPORTED`.
5. **Add contract tests** to `tests/test_host_runtime.py` and behavior tests
   to `tests/test_issue_skills.py`: detection success and failure paths, one
   full lifecycle per op with stubbed host binaries and call-log assertions
   on the exact commands, and the refusal paths. A runtime that fails these
   tests does not ship.
6. **Document it here**: add the runtime to the detection table, both op
   tables, and the capabilities matrix, and list any new error codes.

### Checklist for a new adapter

- [ ] runtime id added to `hr_detect_runtime` with an actionable ambiguous-state error
- [ ] `hr_<op>_<runtime>` for every supported op; refusals for the rest
- [ ] `hr_run` dispatch arms with argument validation
- [ ] contract + behavior tests with stubbed binaries and call-log assertions
- [ ] detection table, op tables, capabilities matrix, error codes updated in this file
