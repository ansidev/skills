# Host Runtime Adapter Contract

`skills/lib/host-runtime.sh` is the single integration boundary between the
`kp-issue-*` skills and the host (terminal multiplexer / desktop app) they run
inside. Skills never invoke host binaries directly; they call the
`skills/lib/host-runtime` CLI (or source the library) and act only on the
normalized JSON envelope it returns.

This document is the contract a new host adapter must satisfy, and the
procedure for adding one.

## Runtime detection

`host-runtime detect` resolves exactly one runtime id by checking in-session
markers before probing host reachability:

| Order | In-session markers | Host/reachability markers | Result |
|---|---|---|---|
| 1 | `HERDR_ENV=1` or `HERDR_ENV=true`, `HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`, and `HERDR_PANE_ID` | `herdr` on PATH | `herdr-tui` |
| 2 | `TERM_PROGRAM=tern`, `TERN_PANE`, and `TERN_EXE` | none | `tern` |
| 3 | `TERM_PROGRAM=ghostty`, `HC_TERMINAL_ID`, and `HC_TERMINAL_SOCKET` | `herdr-app` on PATH; `hc` on PATH; `hc server status` succeeds | `herdr-desktop` |
| 4 | any supported surface marker is incomplete, or its required binary/probe fails | any | `unknown` (error) |
| 5 | no supported in-session markers | none | `unknown` (error) |

Rules that are part of the contract:

- Detection uses only environment variables and binary probes. It never
  inspects UI state, workspace lists, or sidebar ordering.
- A complete in-session marker for TUI or Tern is checked before the Desktop
  reachability probe, so installed host binaries cannot override the active
  surface. An incomplete marker resolves to `unknown` without trying another
  runtime.
- `unknown` is an error outcome with code `DETECT_FAILED`; it is never a
  fallback to another runtime's command path.
- Tern uses git-native worktree operations. Host workspace and agent operations
  return `RUNTIME_UNSUPPORTED` until Tern provides those capabilities.

## wsm-backed contract

The sections below define the target contract for running host-runtime
operations through the `wsm` CLI (v0.0.0 observed surface) instead of calling
host binaries directly. They describe the contract the adapter must satisfy
after the wsm migration; the per-runtime tables under "Operations and command
mappings" continue to describe the current implementation until that migration
lands. Nothing in this section changes runtime behavior by itself.

### wsm tool selection

Once a runtime is detected, wsm-backed operations invoke `wsm` with a fixed
`--tool` value derived only from the detection result (or explicit adapter
configuration). The mapping is total and never falls back to another host:

| Detected runtime | wsm invocation |
|---|---|
| `herdr-tui`, `herdr-desktop` | `wsm --tool herdr …` |
| `tern` | `wsm --tool tern …` |
| `outside` | no wsm call; the existing outside path is unchanged |
| `unknown` / detection failure | no wsm call; the existing `unknown`/`DETECT_FAILED` outcome is returned |

- Selection never probes another host's state to pick a tool.
- `--host` and `--namespace` are fixed by adapter configuration, not supplied
  per call by callers.
- If the `wsm` binary is absent for a wsm-backed runtime, the operation fails
  with `WSM_FAILED`; there is no silent fallback to host-native commands except
  inside the documented agent-operations bridge.

### Identifier model

wsm identifies objects by a `ref` object
`{host, namespace, native_id}`; `native_id` is already scope-qualified by the
tool (observed herdr forms: `wMS` for a space, `wMS:t1` for a tab,
`wMS:p1` for a pane). The adapter contract is:

- Caller-facing IDs (`workspace_id`, terminal/pane addresses) are the wsm
  `native_id` values verbatim. Callers never see or construct `ref.host` or
  `ref.namespace`.
- Operations that address an object by target accept the
  `<kind>:<native_id>` form with `kind` ∈ `space`, `tab`, `pane`
  (e.g. `wsm rename space:wMS New-Label`, `wsm close pane:wMS:p1`).
- Lookup-style operations (`workspace-lookup`, `workspace-get`,
  `planning-context`) accept a bare `native_id` or the workspace label.
- Spaces, tabs, and panes created for an issue are named with the issue key
  (`<ISSUE-KEY>`, e.g. `ASK-43`), preserving the existing naming convention.
- Tern pane `native_id` format is provisional in this contract; the
  implementation must verify it with `wsm list --tool tern --json` before
  locking examples.

### Operation dispositions

Every adapter op has exactly one disposition per wsm tool family. The
vocabulary is fixed: `wsm:<command>` (backed by a wsm command and listed
capability), `bridge:<path>` (transitional adapter-owned host-native path),
`refuse:<CODE>` (typed refusal), `n/a` (adapter-internal; no host call).

| Op | `--tool herdr` | `--tool tern` |
|---|---|---|
| `detect` | n/a — env/probe detection, unchanged | n/a |
| `worktree-create` | git/worktrunk for the repo worktree; `wsm new space <ISSUE-KEY> --dir <worktree_path>` for the host workspace | same |
| `worktree-lookup` | git/worktrunk lookup; `wsm list --json` matched by checkout dir/name to resolve `workspace_id` | same |
| `worktree-rename` | git/worktrunk rename; `wsm rename space:<native_id> <new-key>` when the space exists | same |
| `worktree-remove` | git/worktrunk remove; `wsm close space:<native_id>` for the host workspace | same |
| `workspace-lookup` | `wsm list --json` filtered by `native_id`/name | same |
| `workspace-get` | `wsm list --json` + filter — composite; wsm has no dedicated get | same |
| `workspace-rename` | `wsm rename space:<native_id> <name>` | same |
| `workspace-close` | `wsm close space:<native_id>` | same |
| `planning-context` | `wsm list --json` for workspace/pane state; agent busy detail requires the `agent_status` capability | `agent_status` absent → agent-level busy fields report `unknown`; workspace/pane state still resolved from `list` |
| `agent-start` | `bridge:` herdr native launch (TRANSITIONAL) | `bridge:` tern native launch (TRANSITIONAL) |
| `agent-prompt` | `bridge:` herdr/hc native send (TRANSITIONAL) | `bridge:` tern native send (TRANSITIONAL) |

Composite and partial coverage, explicitly:

- `workspace-get` is a `wsm list` + client-side filter composite, not a
  dedicated wsm command; the contract fixes the filter semantics so
  implementations agree on `found`/`not_found`.
- `planning-context` on `tern` is partial: without `agent_status`, agent-busy
  detail degrades to `unknown` rather than refusing the whole op.
- `worktree-create`/`lookup`/`rename`/`remove` keep git/worktrunk as the
  authority for the repository worktree; wsm only manages the host workspace
  half. Git failure refuses the op before any wsm call.

Worked examples (herdr tool; tern identical except `--tool tern`):

```bash
# create the host workspace for an issue worktree
wsm --tool herdr --json new space ASK-43 --dir /path/to/worktrees/skills/ASK-43

# resolve a workspace id
wsm --tool herdr --json list            # find ref.native_id == "wMS"

# rename / close by target
wsm --tool herdr --json rename space:wMS ASK-44
wsm --tool herdr --json close space:wMS

# planning-context pane state
wsm --tool herdr --json list            # tabs[].layout panes carry surface.status
```

Note: `wsm split`'s `--dir` flag means split *direction* (`row`/`column`), not
a working directory — do not confuse it with `new space|tab --dir`.

### wsm capabilities matrix

Observed against wsm v0.0.0 via `wsm capabilities --json`. This matrix is
version-sensitive; re-verify on wsm upgrades.

| Capability | `herdr` | `tern` |
|---|---|---|
| `agent_status` | yes | no |
| `close` | yes | yes |
| `create_space` | yes | yes |
| `create_tab` | yes | yes |
| `floating_panes` | no | yes |
| `focus` | yes | yes |
| `namespaces` | yes | no |
| `rename` | yes | yes |
| `split` | yes | yes |
| `subscribe` | yes | yes |

When an operation requires a capability the selected tool lacks, the adapter
returns `RUNTIME_UNSUPPORTED` (or the documented partial degradation, as for
`planning-context` on `tern`).

### Agent operations bridge (transitional)

wsm v0.0.0 exposes no agent launch or prompt-send capability, so
`agent-start` and `agent-prompt` remain `bridge:` dispositions: the adapter
invokes the detected host's own native commands (the same `herdr`/`hc` paths
the current implementation uses for `herdr-tui`/`herdr-desktop`, and the tern
equivalents for `tern`).

- The bridge may only call the detected runtime's own host commands; it must
  never substitute another host's binaries.
- The bridge is TRANSITIONAL. Removal condition: wsm reports an agent
  launch/send capability in `wsm capabilities` output; at that point the
  dispositions change to `wsm:<command>` and the bridge code is deleted.
- If neither wsm nor the host bridge can perform the operation for the
  detected runtime, the adapter returns `RUNTIME_UNSUPPORTED`.

## The envelope contract

Every invocation prints exactly one JSON line on stdout:

```json
{ "ok": true,  "runtime": "herdr-tui", "op": "worktree-create",
  "data": { "worktree_path": "...", "workspace_id": "w1" } }
```

```json
{ "ok": false, "runtime": "tern", "op": "agent-start",
  "error": { "code": "RUNTIME_UNSUPPORTED", "message": "..." } }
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

| Op | herdr-tui | herdr-desktop | tern |
|---|---|---|---|
| `worktree-create --issue K --base B [--repo R] [--focus true\|false]` (TUI) | resolve the parent repo workspace from `herdr workspace list`; create or open the issue workspace under it | git-native: `git worktree add <root>/<repo>/K -b K B` | git-native: same as Desktop |
| `worktree-lookup --issue K [--repo R]` | `herdr workspace list` matched against `git worktree list --porcelain` by checkout path | `git worktree list --porcelain` | `git worktree list --porcelain` |
| `worktree-remove --issue K [--force]` | **refused** (`RUNTIME_UNSUPPORTED`) — close the Herdr workspace instead | `wt remove K` or `git worktree remove [+ --force]` + `git branch -D K` | same as Desktop |
| `agent-start --issue K --workspace W --args "..."` (TUI) / `--args "..."` (desktop) | Herdr Pi agent reuse/launch with pane fallback | `hc run --bg --keep --label herdr.issue=K -- <args>` | refused (`RUNTIME_UNSUPPORTED`) |
| `agent-start ... --no-reuse` | skip TUI reuse and launch fresh; no effect on Desktop | no effect (Desktop never reuses) | refused (`RUNTIME_UNSUPPORTED`) |
| `planning-context --issue K --repo R --workspace W` (TUI) / `--repo R` (Desktop and Tern) | classify using checkout and verified pane identity | matching checkout → `unknown`; other checkout → `external` | matching issue worktree path and branch → `current`; otherwise → `external` |
| `agent-prompt --issue K --text "..."` | `herdr agent prompt issue-<lowercased K> "<text>"` | `hc send <terminal> <text>`; terminal resolved via `hc ls --label herdr.issue=K` | refused (`RUNTIME_UNSUPPORTED`) |
| `workspace-close --issue K [--worktree-path P]` | resolve workspace id and close the Herdr workspace | `hc kill` matching issue terminals | refused (`RUNTIME_UNSUPPORTED`) |
| `worktree-rename --from <old-key> --to <new-key> [--repo R] [--focus true\|false]` | resolve `<old-path>` for branch `<old-key>` (missing → `WORKTREE_NOT_FOUND`), refuse an existing `<dirname(old-path)>/<new-key>` (`WORKTREE_RENAME_FAILED`, `stage=destination-exists`) and a missing parent repo workspace (`REPO_WORKSPACE_NOT_FOUND`) before any mutation; snapshot the old workspace's panes (`herdr pane list --workspace <old-ws>`); `git branch -m <old> <new>` then `git worktree move <old-path> <new-path>` from the repo root; `herdr worktree open --workspace <parent> --path <new-path> --label <new-key> [--no-focus]`; `herdr pane move <pane-id> --new-tab --workspace <new-ws>` per old pane; `herdr tab close <stub-tab>`; `herdr workspace close <old-ws>` | **refused** (`RUNTIME_UNSUPPORTED`) before any mutation — rename the branch and move the worktree by hand with `git branch -m` / `git worktree move` | git-only: resolve `<old-path>` (missing → `WORKTREE_NOT_FOUND`), refuse an existing destination (`stage=destination-exists`), then `git branch -m <old> <new>` and `git worktree move <old-path> <new-path>`; reports `host_relink: "unsupported"` |
| `workspace-get --workspace-id <W>` | `herdr workspace get <W>`: parse `result.workspace.{workspace_id,label,worktree.checkout_path}` → `{state:"found", workspace_id, label, checkout_path}`; absent workspace → `{state:"not_found", workspace_id}` | **refused** (`RUNTIME_UNSUPPORTED`) — inspect workspaces in the Herdr app | **refused** (`RUNTIME_UNSUPPORTED`) |
| `workspace-rename --workspace-id <W> --label <L>` | `herdr workspace rename <W> <L>` → `{renamed:1, workspace_id, label}`; failure → `WORKSPACE_RENAME_FAILED` | **refused** (`RUNTIME_UNSUPPORTED`) — rename the workspace in the Herdr app | **refused** (`RUNTIME_UNSUPPORTED`) |

`<root>` is `$HR_WORKTREE_ROOT` (default `~/projects/worktrees`). `<repo>` is
the leaf name of `--repo` when given, otherwise the parent of the git common
dir. Detection returns an error when no supported session can be identified.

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

| Op | herdr-tui | herdr-desktop | tern | unknown |
|---|---|---|---|---|
| detect | ✅ | ✅ | ✅ | ❌ `DETECT_FAILED` |
| worktree-create | ✅ (via Herdr) | ✅ (git/wt) | ✅ (git/wt) | ❌ `DETECT_FAILED` |
| worktree-lookup | ✅ (+ workspace id) | ✅ | ✅ | ❌ `DETECT_FAILED` |
| worktree-remove | ❌ `RUNTIME_UNSUPPORTED` | ✅ | ✅ | ❌ `DETECT_FAILED` |
| agent-start | ✅ | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ❌ `DETECT_FAILED` |
| agent-prompt | ✅ | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ❌ `DETECT_FAILED` |
| workspace-close | ✅ | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ❌ `DETECT_FAILED` |
| planning-context | ✅ | ✅ | ✅ (`current` or `external`, verified by worktree path and branch) | ❌ `DETECT_FAILED` |
| worktree-rename | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ✅ (git-native) | ❌ `DETECT_FAILED` |
| workspace-get | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ❌ `RUNTIME_UNSUPPORTED` | ❌ `DETECT_FAILED` |
| workspace-rename | ✅ | ❌ `RUNTIME_UNSUPPORTED` | ❌ `RUNTIME_UNSUPPORTED` | ❌ `DETECT_FAILED` |

Explicit refusals are part of the contract, not gaps: a caller that cannot do
something gets a typed error envelope it can report, instead of a silent skip
or a wrong-host command.

## Error codes

| Code | Meaning | Caller guidance |
|---|---|---|
| `DETECT_FAILED` | host signals are contradictory or incomplete | stop and report the message; never fall back to another host's commands |
| `WSM_FAILED` | a `wsm` invocation failed: non-zero exit, malformed JSON output, or a missing expected field | report the embedded redacted diagnostic; do not retry blindly and do not fall back to another host's commands |
| `INVALID_ARGS` | unknown op, unknown option, or a required option is missing | fix the invocation |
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
  leaking secrets or flooding the caller. Every vendored adapter copy defines
  the same helper; a copy that references it without defining it is a defect.
- **Planning entry never launches on unproven identity.** `planning-context`
  reports evidence (`current` / `external` / `unknown`) plus the verified
  worktree path and a reason; the planning skill owns the decision. A failed
  lookup or mismatched repository identity is an error envelope, never
  `current`, and launch failures never advance issue status. Planning launches
  pass `--no-reuse` until an adapter can return an exact addressable reuse
  target with a confirmed delivery result.
- **No inference.** The base branch is always caller-supplied; IDs (pane,
  workspace, terminal) are always read from command output, never assumed.
- **wsm boundary.** Under the wsm-backed contract, git/worktrunk remain the
  sole authority for repository worktree create/remove/rename; wsm manages
  only the host workspace half. wsm stderr and diagnostics pass through the
  same `hr_diagnostic` redaction and truncation as host-command output.
- **wsm close policy.** `wsm close` is invoked without `--force` unless the
  operation being replaced already performed an unconditional close; a
  confirmation-blocking close surfaces as `WSM_FAILED`, never as a silent
  forced close.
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
   - refuse unsupported ops with `RUNTIME_UNSUPPORTED` instead of skipping.
4. **Wire the dispatch** in `hr_run`: add `<runtime>` to each op's `case`
   arm with the required argument validation. Ops the host does not support
   get an arm that fails with `RUNTIME_UNSUPPORTED`.
5. **Add contract tests** to `tests/test_host_runtime.py` and behavior tests
   to `tests/test_issue_skills.py`: detection success and failure paths, one
   full lifecycle per op with stubbed host binaries and call-log assertions
   on the exact commands, and the refusal paths. A runtime that fails these
   tests does not ship.
6. **Register the wsm tool**: the runtime's host must be a registered `wsm`
   tool (`wsm tool list`) exposing the capabilities the ops need; map the
   detected runtime id to its `--tool` value in the wsm tool-selection table.
   Ops wsm cannot cover keep `bridge:` or `refuse:` dispositions — never a
   silent host-native fallback outside the agent-operations bridge.
7. **Document it here**: add the runtime to the detection table, both op
   tables, the wsm capabilities matrix, and the error codes, and list any new
   error codes.

### Checklist for a new adapter

- [ ] runtime id added to `hr_detect_runtime` with an actionable ambiguous-state error
- [ ] runtime mapped to a `wsm --tool` value (or explicitly excluded from wsm-backed ops)
- [ ] wsm capabilities for the tool recorded in the capabilities matrix; missing capabilities have typed outcomes
- [ ] identifier format (`native_id` shapes for space/tab/pane) verified against `wsm list --tool <tool> --json`
- [ ] `hr_<op>_<runtime>` for every supported op; refusals for the rest
- [ ] `hr_run` dispatch arms with argument validation
- [ ] contract + behavior tests with stubbed binaries and call-log assertions
- [ ] detection table, op tables, capabilities matrix, error codes updated in this file
