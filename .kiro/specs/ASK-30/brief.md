# Brief: ASK-30

## Problem

When a Kanpal issue key changes (for example ASK-7 → ASK-28 after a project-wide
renumbering), every local artifact keyed by the old key goes stale: the git
branch, the git worktree directory, the Herdr workspace label and its linked
`checkout_path`, the spec folder under `docs/specs/`, and tracked in-repo
references. Today the propagation is done by hand, ad hoc, and each rename has
traps that are easy to miss:

- `git worktree move` + `git branch -m` leave Herdr workspaces pointing at the
  old checkout path (stale `checkout_path` records); `herdr workspace rename`
  changes the label only, never the linked worktree path.
- Re-opening the moved worktree with `herdr worktree open` creates a **new**
  workspace; the old workspace's panes must be moved into it and the leftover
  stub tab/workspace cleaned up.
- Feature-named spec folders (`docs/specs/<feature>/`) must be renamed to the
  current `ASK-<N>` key convention with `spec.json` `name`, doc titles, and
  internal path references updated — while historical claims (for example
  "verified on branch ASK-7 at <sha>") are updated only where they name the
  branch/issue, never rewritten.
- Commit subjects and other, older ASK-N keys elsewhere in the repo are
  historical and out of scope.

A real instance already happened: commit `7798faa` renamed
`docs/specs/retired-spec-dependency-cleanup/` to `docs/specs/ASK-28/` by hand
and refreshed the key references across `brief.md`, `design.md`,
`requirements.md`, `research.md`, `tasks.md`, and `spec.json`.

## Current State

- No skill owns an issue-key rename. `skills/` has 13 local skills; there is no
  `kp-issue-rename` directory, no entry for it in `config.yaml`, and no row or
  heading for it in `docs/skill-dependencies.md`.
- `skills/lib/host-runtime.sh` implements only create/lookup/remove for
  worktrees, lookup/close for workspaces, planning-context, and agent launch and
  prompt. There is no rename-capable operation and no `workspace-get`
  counterpart to the existing `workspace-lookup`.
- The adapter copies have drifted: `skills/kp-issue-finish/lib/host-runtime.sh`
  (984 lines) is the newest copy and the only one with `hr_workspace_lookup_tui`
  and the two-state `worktree-lookup` parser; `kp-issue-plan` and
  `kp-issue-start` share an older 922-line copy; the shared
  `skills/lib/host-runtime.sh` differs from all of them. `AGENTS.md` states the
  copies must be updated together.
- `docs/host-runtime.md` documents the contract (envelope, operations table,
  capabilities matrix, error codes, invariants) but no rename operation.

## Desired Outcome

A new `kp-issue-rename` skill, invoked as
`/kp-issue-rename --from <old-key> --to <new-key>`, that propagates one issue-key
rename across git, Herdr, the spec folder, and tracked references with no manual
git or Herdr commands, and stops on any mismatch before mutating anything:

- New key verified in Kanpal with `kanpal_get_issue`; local artifacts under the
  old key (worktree, branch `<old-key>`, or spec folder) must exist; a mismatch
  stops before any change.
- All host lifecycle operations go through the vendored `lib/host-runtime`
  adapter, extended with rename-capable operations; `runtime: "unknown"` stays a
  stop condition; no direct `herdr`/`hc` calls in the skill.
- The git branch, worktree directory, Herdr workspace label, and linked
  `checkout_path` all end on `<new-key>`, with the stale-path quirk (re-open,
  pane move, stub cleanup) handled inside the adapter.
- `docs/specs/<old-key>/` (or the feature-named folder located for the old key)
  is renamed to `docs/specs/<new-key>/`, with `spec.json` `name`, doc titles,
  and internal path references updated.
- Tracked `<old-key>` references in the worktree are updated via a git-grep
  driven sweep, leaving historical keys and commit subjects alone.
- Registered in `config.yaml`, documented in `docs/skill-dependencies.md`
  (matrix row + per-skill heading + inventory count + verification stamp) and in
  `docs/host-runtime.md` (operation row, capabilities row, error codes), ships a
  vendored `lib/host-runtime` copy, and adds tests per repo conventions.
- Finishes with a fresh-evidence verification checklist (no tracked `<old-key>`
  via `git grep`, `git worktree list`, `herdr workspace get` through the adapter)
  and runs `python3 -m unittest discover -s tests -p 'test_*.py'`.

## Approach

Chosen: **Approach A — dedicated compound lifecycle ops in the adapter, skill
owns artifact propagation.**

- The adapter gains rename-capable operations: `worktree-rename` (git
  `branch -m` + `git worktree move`; on `herdr-tui`, re-open the moved worktree
  under the parent repo workspace, `pane move … --new-tab` across, close the old
  stub tab/workspace, and return the new `worktree_path`, `branch`,
  `workspace_id`, `previous_workspace_id`, and panes moved) and
  `workspace-get` / `workspace-rename` for label and `checkout_path`
  verification. `outside` uses plain git; `herdr-desktop` uses plain git plus
  label handling or `RUNTIME_UNSUPPORTED` where no equivalent exists.
- The adapter is reconciled from `kp-issue-finish`'s newest copy into
  `skills/lib/host-runtime.sh`, adding the new ops, and synced to every vendored
  copy including the new skill's.
- The skill owns everything host-independent: Kanpal verification, spec folder
  location and rename, `spec.json`/doc-title/path updates, the git-grep sweep,
  and the verification checklist.

Rejected — **Approach B (atomic ops, skill orchestrates the quirk)**: one small
op per host command (`worktree-move`, `workspace-rename`, `workspace-reopen`,
`pane-move`, `workspace-get`) with the stale-path sequence in SKILL.md prose.
Moves host-specific quirk knowledge back into the skill, multiplies the ops and
failure points.

Rejected — **Approach C (single `issue-key-rename` adapter op)**: one composite
op doing branch, worktree, workspace label, relink, and pane moves in one
envelope. Smallest skill, but partial-failure recovery is opaque and the adapter
would become issue-key-semantic instead of host-lifecycle-shaped.

## Scope

- **In**:
  - `skills/kp-issue-rename/SKILL.md` (frontmatter, arguments, rules, workflow,
    verification checklist) plus `lib/host-runtime`, `lib/host-runtime.sh`
    (vendored), and `scripts/script.sh` for `kp-issue-*` parity.
  - Adapter rename ops in `skills/lib/host-runtime.sh`, with all vendored copies
    synced (`kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`,
    `kp-issue-rename`).
  - `docs/host-runtime.md`: operation/command-mapping row, capabilities row, any
    new error codes, invariant bullet if needed.
  - `config.yaml`: local `kp-issue-rename` entry.
  - `docs/skill-dependencies.md`: matrix row, per-skill heading, inventory count
    13 → 14, verification stamp refresh.
  - Tests: host-runtime contract tests for the new ops and the vendored copies
    list, and skill behavior/script-wrapper tests following existing unittest
    helpers.
  - `.kiro/specs/ASK-30/` (this brief and the generated spec documents).
- **Out**:
  - Rewriting commit messages or git history.
  - Renumbering other stale keys repo-wide.
  - Editing Kanpal issue descriptions unless the user asks.
  - Historical claims that do not name the branch or issue.

## Boundary Candidates

- Adapter rename operations (host lifecycle: branch, worktree directory,
  workspace label + `checkout_path` relink, pane move, stub cleanup) and their
  vendored sync.
- Skill orchestration (argument parsing, Kanpal + local-artifact verification,
  operation ordering, stop conditions, report).
- Artifact propagation (spec-folder rename, `spec.json` name, doc titles,
  internal path references, git-grep reference sweep).
- Registration and documentation (`config.yaml`, `docs/skill-dependencies.md`,
  `docs/host-runtime.md`) and regression tests.

## Out of Boundary

- Commit subjects, old ASK-N keys in historical docs not naming this issue's
  branch/issue, and other repos' artifacts.
- Kanpal issue description rewrites.
- Changing `kp-issue-plan`, `kp-issue-start`, `kp-issue-new`, or
  `kp-issue-finish` behavior (their vendored adapter copies are synced only).

## Upstream / Downstream

- **Upstream**: `skills/lib/host-runtime.sh` contract and `docs/host-runtime.md`;
  Kanpal MCP tools (`kanpal_get_issue`); Herdr CLI surface (`workspace
  rename/get/list/close`, `worktree open/list`, `pane list/move`, `tab close`);
  git worktree/branch commands; `skills/kp-issue-finish` adapter copy as the
  newest base.
- **Downstream**: any future issue renumbering or key migration; the
  `docs/specs/<ASK-N>` naming convention; the dependency matrix and
  host-runtime contract that document the skill.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/ASK-28/` (the manual rename instance referenced as
  the precedent), `docs/specs/skill-dependencies/` (owns the dependency
  document whose matrix/section/stamp this issue extends), and
  `docs/specs/issue-planning-recursion/` (adapter copy parity). These are
  adjacent only; no existing spec is rewritten.

## Constraints

- The skill must never call `herdr`/`hc` directly; every host lifecycle
  operation goes through the vendored `lib/host-runtime` adapter, and
  `runtime: "unknown"` is always a stop condition.
- Adapter copies stay self-contained per skill directory and must be synced
  together per `AGENTS.md`.
- Repository tests (`python3 -m unittest discover -s tests -p 'test_*.py'`) and
  `skill-manager-cli apply --dry-run` must pass.
- Preserve existing `kp-issue-*` frontmatter keys and Markdown style.
- Spec folder for this issue is `.kiro/specs/ASK-30/` (the current `ASK-<N>`
  convention).
