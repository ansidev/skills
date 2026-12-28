# Design Document: ASK-30

## Overview

Two layers change together:

1. **The host-runtime adapter** gains three operations — `worktree-rename`,
   `workspace-get`, `workspace-rename` — reconciled on top of the newest
   vendored copy (`kp-issue-finish`, 984 lines) and synced to `skills/lib` and
   every `kp-issue-*` skill.
2. **A new skill, `kp-issue-rename`**, orchestrates verification, calls the
   adapter, renames the spec folder and its documents, sweeps tracked references
   with git, and proves completion with a fresh-evidence checklist.

There is no new daemon, store, or dependency. The design's job is to pin the
operation contracts (options, data envelopes, failure stages, per-runtime
capabilities), the skill's stop conditions, and the file boundaries so
implementation and review are mechanical.

> Template note: `docs/settings/templates/specs/design.md` does not exist in this
> repository (`docs/settings/templates/specs/` ships only `init.json` and
> `requirements-init.md`). This document follows the structure used by the
> existing specs under `docs/specs/`.

## Goals

- One invocation, `/kp-issue-rename --from <old-key> --to <new-key>`, renames
  branch, worktree directory, Herdr workspace label and `checkout_path`, spec
  folder, and tracked references, with no manual git or Herdr commands.
- The stale-`checkout_path` quirk lives inside the adapter, not in SKILL.md.
- Every existing failure becomes a typed envelope with a stage name, and the
  skill stops and reports rather than claiming completion.
- The shared adapter and all vendored copies converge to one identical
  `host-runtime.sh`; the skill is registered, documented, and tested like its
  siblings.

## Non-Goals

- Rollback of a partially completed rename (the operator inspects the reported
  stage and finishes by hand).
- Renaming on `herdr-desktop` (refused before mutation with
  `RUNTIME_UNSUPPORTED`).
- Rewriting commit messages, renumbering unrelated stale keys, or editing Kanpal
  issue descriptions.
- Changing the behavior of `kp-issue-plan`, `kp-issue-start`, `kp-issue-new`, or
  `kp-issue-finish` (only their vendored adapter copies are replaced).
- Adding lint, CI, or frontmatter enforcement.

## Boundary Commitments

### This Spec Owns

- `skills/lib/host-runtime.sh` (reconcile base + three new ops + dispatch +
  options) and its sync to `skills/kp-issue-{plan,start,finish}/lib/host-runtime.sh`.
- `skills/kp-issue-rename/` (SKILL.md, `lib/host-runtime`,
  `lib/host-runtime.sh`, `scripts/script.sh`).
- `docs/host-runtime.md` rows for the three ops.
- `config.yaml` local-skill entry and `docs/skill-dependencies.md` record for
  `kp-issue-rename`.
- Tests for the new ops, the synced copies, the skill document, and the script
  wrapper.
- `.kiro/specs/ASK-30/`.

### Out of Boundary

- `skills/kp-issue-{plan,start,new,finish}/SKILL.md` and
  `skills/kp-issue-finish/lib/workspace-id-for-path.sh`.
- `skills/lib/host-runtime` wrapper (already identical everywhere) and the
  existing op contracts (create/lookup/remove/close/planning-context/agent).
- Any behavior of the Kiro skills, Kanpal MCP server, or the `herdr` binary.
- Historical specs other than the one the skill renaming touches at runtime.

### Allowed Dependencies

- Inbound: `kanpal` MCP (`kanpal_get_issue`), `bash`, `git`, `python3`, and the
  host binaries the adapter already wraps (`herdr`, `wt` optional, `hc`).
- Outbound to consumers: the JSON envelope contract in
  `docs/host-runtime.md`; skills call `<skill-directory>/lib/host-runtime`.
- No new external library, service, or environment variable.

### Revalidation Triggers

- `herdr worktree open`, `herdr pane move`, `herdr tab close`, `herdr workspace
  get|rename` change their flags or JSON shape.
- `skills/lib/host-runtime.sh` gains a new op or changes the envelope contract.
- A new `kp-issue-*` skill is added or an existing one is removed (adapter sync
  loops, inventory count, matrix).
- `docs/host-runtime.md` operation table or capabilities matrix changes shape.

## Architecture

Dependency direction: **skill (SKILL.md) → vendored adapter → host binaries**.
The skill never reaches past the adapter, and the adapter never reads spec files
or Kanpal.

```mermaid
graph TB
    Operator --> Skill[kp-issue-rename SKILL.md]
    Skill --> Kanpal[kanpal MCP]
    Skill --> Adapter[vendored lib host-runtime]
    Skill --> Git[git branch and worktree and grep]
    Skill --> Spec[docs specs folder and files]
    Adapter --> Herdr[herdr CLI]
    Adapter --> Git
    Adapter --> Hc[hc CLI]
    Herdr -.->|workspace get label and checkout_path| Adapter
```

Sequence of one successful rename:

```mermaid
sequenceDiagram
    participant Op as Operator
    participant Sk as kp-issue-rename
    participant Kp as kanpal
    participant Ad as host-runtime
    participant Gt as git
    participant Hd as herdr
    Op->>Sk: --from OLD --to NEW
    Sk->>Ad: detect
    Ad-->>Sk: runtime
    Sk->>Kp: kanpal_get_issue NEW
    Kp-->>Sk: issue or not found
    Sk->>Ad: worktree-lookup --issue OLD --repo R
    Ad-->>Sk: old path
    Sk->>Ad: worktree-rename --from OLD --to NEW --repo R
    Ad->>Gt: branch -m and worktree move
    Ad->>Hd: worktree open under parent workspace
    Ad->>Hd: pane move each old pane new-tab
    Ad->>Hd: tab close stub and workspace close old
    Ad-->>Sk: new path and workspace id
    Sk->>Ad: workspace-get and optional workspace-rename
    Sk->>Gt: git mv spec folder
    Sk->>Sk: update spec.json titles paths and git grep sweep
    Sk->>Ad: workspace-get for final evidence
    Sk-->>Op: checklist report
```

## File Structure Plan

| File | Action | Responsibility |
|---|---|---|
| `skills/lib/host-runtime.sh` | modify | Reconciled base + `--from/--to/--label` options + `worktree-rename`, `workspace-get`, `workspace-rename` arms and adapters. |
| `skills/kp-issue-plan/lib/host-runtime.sh` | replace | Synced copy of the reconciled adapter. |
| `skills/kp-issue-start/lib/host-runtime.sh` | replace | Synced copy of the reconciled adapter. |
| `skills/kp-issue-finish/lib/host-runtime.sh` | replace | Synced copy of the reconciled adapter (keeps `lib/workspace-id-for-path.sh`). |
| `skills/kp-issue-rename/lib/host-runtime.sh` | new | Vendored copy shipped with the new skill. |
| `skills/kp-issue-rename/lib/host-runtime` | new | Same 276-byte wrapper as every sibling. |
| `skills/kp-issue-rename/scripts/script.sh` | new | Compatibility wrapper sourcing the shared adapter with an op allowlist that includes the new ops. |
| `skills/kp-issue-rename/SKILL.md` | new | Skill contract: arguments, rules, pre-flight, propagation, sweep, verification checklist, report. |
| `docs/host-runtime.md` | modify | Operation mappings, capabilities matrix, error codes, safety invariant for the three ops. |
| `config.yaml` | modify | Local `kp-issue-rename` entry (`state: installed`). |
| `docs/skill-dependencies.md` | modify | Matrix row, `### kp-issue-rename` section, inventory count 13 → 14, shared-prereq `Required by:`, refreshed stamp. |
| `tests/test_host_runtime.py` | modify | Contract tests for the three ops (stubbed `herdr`/`git`, call-log assertions, refusal paths) and vendored-copy loops including the new skill. |
| `tests/test_issue_skills.py` | modify | SKILL.md content probes (required text, forbidden `herdr`/`hc` invocations) and script-wrapper behavior tests. |

## Components & Interfaces

| Component | Domain | Intent | Requirements |
|---|---|---|---|
| Adapter rename ops | Host lifecycle | Rename worktree/branch/workspace and read/rename a workspace label | 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 7.1 |
| `kp-issue-rename` skill | Operator workflow | Verify, order operations, propagate artifacts, report evidence | 1.1–1.4, 3.5, 4.1–4.5, 5.1–5.5, 6.1, 6.2, 7.2, 7.5 |
| Registration & docs | Repository inventory | Installable, discoverable, contract-documented | 6.3, 6.4, 6.5, 6.6 |
| Tests | Verification | Contract + behavior proof | 7.3, 7.4 |

### Adapter rename operations (`skills/lib/host-runtime.sh`)

New options accepted by `hr_run`: `--from <key>`, `--to <key>`, `--label <text>`.
Unknown options still fail `INVALID_ARGS`.

**`worktree-rename --from <old-key> --to <new-key> [--repo R] [--focus true|false]`**

Both `--from` and `--to` are required (`INVALID_ARGS` otherwise). The op is
atomic from the caller's view only in so far as every failure names its stage in
`error.message` (`stage=…`); no rollback is attempted.

| Runtime | Behavior | `data` on success |
|---|---|---|
| `herdr-tui` | 1. Resolve `<old-path>` for branch `<old-key>` (existing git lookup); missing → `WORKTREE_NOT_FOUND`. 2. New path = `<dirname(old-path)>/<new-key>`; existing destination → `WORKTREE_RENAME_FAILED stage=destination-exists` (before any mutation). 3. Resolve parent repo workspace via `herdr workspace list`; missing → `REPO_WORKSPACE_NOT_FOUND` (before mutation). 4. Look up any workspace whose `checkout_path` is `<old-path>` and list its panes (`herdr pane list --workspace <id>`); zero panes/absent workspace is allowed. 5. `git branch -m <old> <new>` then `git worktree move <old-path> <new-path>` (from the repo root). 6. `herdr worktree open --workspace <parent> --path <new-path> --label <new-key> [--no-focus]`; parse new workspace id and its active tab id. 7. For each old pane id: `herdr pane move <pane-id> --new-tab --workspace <new-ws>`. 8. If the new workspace's stub tab still exists and other tabs were added, `herdr tab close <stub-tab-id>`. 9. If an old workspace existed, `herdr workspace close <old-ws>`. | `{worktree_path, branch, previous_worktree_path, previous_branch, workspace_id, previous_workspace_id|null, parent_workspace_id, panes_moved, stub_tab_closed, host_relink:"done"}` |
| `outside` | Steps 1, 2 (`WORKTREE_RENAME_FAILED` on destination exists), 5 only. | `{worktree_path, branch, previous_worktree_path, previous_branch, workspace_id:null, previous_workspace_id:null, panes_moved:0, host_relink:"unsupported"}` |
| `herdr-desktop` | Refused **before any mutation**: `RUNTIME_UNSUPPORTED` with a message naming the alternative (git rename by hand). | — |

Failure codes used: `INVALID_ARGS`, `DETECT_FAILED`, `WORKTREE_NOT_FOUND`,
`REPO_WORKSPACE_NOT_FOUND`, `WORKSPACE_LIST_FAILED`,
`WORKSPACE_LIST_PARSE_FAILED`, `WORKTREE_RENAME_FAILED` (message carries
`stage=git-branch|git-move|workspace-open|pane-move|stub-tab-close|old-workspace-close`
and the redacted diagnostic), `CLOSE_FAILED`.

**`workspace-get --workspace-id <W>`**

| Runtime | Behavior | `data` |
|---|---|---|
| `herdr-tui` | `herdr workspace get <W>`; parse `result.workspace.{workspace_id,label,worktree.checkout_path}`. Command/parse failure → `WORKSPACE_GET_FAILED`. Absent workspace is `state:"not_found"`. | `{state:"found", workspace_id, label, checkout_path}` or `{state:"not_found", workspace_id}` |
| `outside` | No host workspace exists. | `{state:"unsupported", reason:"outside host"}` |
| `herdr-desktop` | Refused. | `RUNTIME_UNSUPPORTED` |

**`workspace-rename --workspace-id <W> --label <L>`**

| Runtime | Behavior | `data` |
|---|---|---|
| `herdr-tui` | `herdr workspace rename <W> <L>`; failure → `WORKSPACE_RENAME_FAILED`. | `{renamed:1, workspace_id, label}` |
| `outside` | No-op success. | `{renamed:0, note:"outside host: nothing to rename"}` |
| `herdr-desktop` | Refused. | `RUNTIME_UNSUPPORTED` |

New error codes documented in `docs/host-runtime.md`: `WORKTREE_RENAME_FAILED`,
`WORKSPACE_GET_FAILED`, `WORKSPACE_RENAME_FAILED`. New safety-invariant bullet:
**stage-named failures** — a compound rename that fails mid-sequence reports the
stage in `error.message` and never retries automatically.

### `kp-issue-rename` skill (`skills/kp-issue-rename/SKILL.md`)

Frontmatter: `name`, `description`, `license` (same keys as `kp-issue-start`).

Invocation: `/kp-issue-rename --from <old-key> --to <new-key> [--spec <folder>]
[--repo <main-checkout>]`.

Parsing rules:

- `--from` and `--to` are required; a missing key stops with a report, never a
  guessed key.
- `--spec` overrides feature-named spec folder detection.
- `--repo` names the main checkout; default resolves from the git common
  directory. Every git and adapter call uses this absolute path.

Rules (numbered, MUST/NEVER):

1. Verify before mutating: `kanpal_get_issue` must find `<new-key>`, and local
   `<old-key>` artifacts must exist; any mismatch stops with zero changes.
2. Every host operation goes through `<skill-directory>/lib/host-runtime`; a
   missing adapter or `runtime: "unknown"` is a stop condition; never call
   `herdr`/`hc` directly.
3. Never create a second branch, worktree, or workspace; never overwrite an
   existing `<new-key>` branch, worktree path, spec folder, or workspace.
4. Non-goals: no commit message rewriting, no repo-wide stale-key renumbering,
   no Kanpal description edits unless the operator asks.
5. Fresh evidence only: a failed verification check is reported and completion is
   never claimed.

Workflow sections:

- **Pre-flight verification** — detect runtime; `kanpal_get_issue {key: new}`;
  `worktree-lookup --issue <old> --repo <repo>` or branch/spec-folder existence;
  conflict checks (branch `<new>`, `<root>/<repo>/<new>`, `docs/specs/<new>`
  must not exist). Any failure stops.
- **Spec folder location** — `docs/specs/<old-key>/` if present; else `--spec`
  value if supplied; else scan `docs/specs/*/spec.json` `name` and file content
  for the old key. Zero or multiple matches stop and ask the operator.
- **Host and git rename** — `worktree-rename --from <old> --to <new> --repo
  <repo>`; then `workspace-get --workspace-id <new-ws>`; if `label` is not
  `<new-key>`, `workspace-rename --workspace-id <new-ws> --label <new-key>` and
  re-read. On `outside`, the adapter's `host_relink:"unsupported"` is reported,
  not treated as failure.
- **Spec propagation** — rename the folder to `docs/specs/<new-key>` with
  `git mv` (plain `mv` when untracked); set `spec.json` `name`; update document
  titles that name the issue key and internal path references; leave commit
  SHAs, dates, and historical narrative facts untouched.
- **Tracked reference sweep** — from the new worktree path, list files with
  `git grep -l <old-key>`; update occurrences that name the issue, branch,
  worktree, or spec path; preserve occurrences of other `ASK-N` keys and
  historical claims; re-run `git grep` and record exceptions with reasons.
- **Verification checklist** — fresh evidence for: `git grep <old-key>` empty;
  `git worktree list --porcelain` shows the moved path on branch `<new-key>`;
  `workspace-get` reports label `<new-key>` and the moved `checkout_path`;
  repository tests (`python3 -m unittest discover -s tests -p 'test_*.py'`) when
  the worktree has `tests/`, otherwise reported as N/A; every failed check blocks
  the completion claim.
- **Report** — table of `Check | Result | Evidence`.

### Registration and documentation

- `docs/host-runtime.md`: three operation rows, three capabilities rows, three
  error codes, one safety-invariant bullet.
- `config.yaml`: `- name: kp-issue-rename` / `state: installed` under the local
  provider, ordered with the other `kp-issue-*` entries.
- `docs/skill-dependencies.md`: matrix row (MCP `kanpal`, siblings none, CLI
  `bash`/`git`/`python3`, env none, vendored adapter required); `### kp-issue-rename`
  section listing required items, setup, and the adapters ops used; scope count
  13 → 14; `Required by:` list gains `kp-issue-rename`; refreshed stamp with the
  commit and UTC date.

## Testing Strategy

| Test area | What it verifies | Location |
|---|---|---|
| `worktree-rename` on `herdr-tui` | Exact command order and flags in the stub call log (`git branch -m`, `git worktree move`, `worktree open --no-focus`, `pane move --new-tab`, `tab close`, `workspace close`), returned envelope fields, and refusal on existing destination before any mutation | `tests/test_host_runtime.py` |
| `worktree-rename` on `outside` | git-only rename envelope with `host_relink:"unsupported"`; `REPO_WORKSPACE_NOT_FOUND` and `WORKTREE_NOT_FOUND` paths | `tests/test_host_runtime.py` |
| `worktree-rename` on `herdr-desktop` | `RUNTIME_UNSUPPORTED` before any mutation | `tests/test_host_runtime.py` |
| `workspace-get` / `workspace-rename` | `found`/`not_found` payloads, label rename call, `outside` no-op, desktop refusal | `tests/test_host_runtime.py` |
| Vendored copies | All four `skills/*/lib/host-runtime.sh` define the new ops and `hr_diagnostic`; existing truthy-env and redaction loops include `kp-issue-rename` | `tests/test_host_runtime.py` |
| SKILL.md contract | Required phrases present (arguments, stop conditions, checklist) and forbidden direct host invocations absent | `tests/test_issue_skills.py` |
| `scripts/script.sh` wrapper | Accepts the new ops and rejects unknown ones with `INVALID_ARGS` | `tests/test_issue_skills.py` |
| Repo regression | `python3 -m unittest discover -s tests -p 'test_*.py'` and `skill-manager-cli apply --dry-run` pass | local run |

## Requirements Traceability

| Requirement | Summary | Components |
|---|---|---|
| 1.1, 1.2, 1.3, 1.4 | Invocation parse, Kanpal + local-artifact verification, zero mutation before pass | `kp-issue-rename` skill |
| 2.1, 2.2, 2.3, 2.4, 2.5 | Adapter boundary, documented rename ops, unknown stop, outside git-only, typed refusals | Adapter rename ops, skill, `docs/host-runtime.md` |
| 3.1, 3.2, 3.3, 3.4, 3.5 | Branch/worktree move, herdr label + `checkout_path`, pane preservation, stub cleanup, no duplicates | Adapter `worktree-rename`, skill |
| 4.1, 4.2, 4.3, 4.4, 4.5 | Spec folder rename, feature-named detection and `--spec`, `spec.json` name, titles/paths, history preserved | `kp-issue-rename` skill |
| 5.1, 5.2, 5.3, 5.4, 5.5 | git-grep sweep, no history rewrite, no repo-wide keys, no Kanpal edits, residual reporting | `kp-issue-rename` skill |
| 6.1, 6.2, 6.3, 6.4, 6.5, 6.6 | SKILL.md, vendored adapter, config entry, dependency doc, host-runtime doc, synced copies | Skill files, `config.yaml`, `docs/*.md` |
| 7.1, 7.2, 7.3, 7.4, 7.5 | Fresh evidence checklist, failure reporting, tests, suite + dry-run pass, test command in checklist | Skill, tests |

## Open Questions / Risks

- **Running from inside the moved worktree.** A terminal whose cwd is the old
  worktree path sees a deleted directory after `git worktree move`. The skill
  mitigates by resolving the main checkout and addressing everything with
  absolute `git -C <path>` calls; the operator's shell may still need `cd`.
  Recorded as a documented note in the skill, not a separate recovery flow.
- **Pane move failure mid-sequence.** If `pane move` fails after the git move,
  the worktree is renamed but panes remain in the old workspace, which points at
  a missing path. The adapter reports `stage=pane-move`; the skill reports the
  envelope and stops. Operators can move panes manually or re-run from the
  documented recovery note.
- **Herdr stub tab shape.** The design assumes the workspace created by
  `herdr worktree open` has one initial tab (`active_tab_id`) that becomes a stub
  once panes are moved in as new tabs. Implementation validates this against the
  `herdr workspace get` payload and skips the close when the tab id cannot be
  determined, recording `stub_tab_closed:false` instead of failing.
