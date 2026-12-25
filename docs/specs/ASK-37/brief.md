# Brief: ASK-37

## Problem

The five legacy `kp-issue-<command>` skills (`new`, `plan`, `start`, `finish`,
`rename`) still duplicate the canonical `kp-issue` implementation. Each
`skills/kp-issue-<command>/SKILL.md` carries a full workflow body that has
drifted from `skills/kp-issue/commands/<command>.md`, and four legacy
directories still ship hand-synced copies of `lib/host-runtime*` while five
ship their own `scripts/script.sh` (plus `kp-issue-plan/scripts/zx-import.sh`).
Keeping two copies of every workflow and runtime asset invites drift, and the
duplicated legacy assets are indistinguishable from real dependencies.

## Current State

- `skills/kp-issue/SKILL.md` dispatches `/kp-issue <command> <inputs>` to
  `skills/kp-issue/commands/<command>.md`; all five subcommands were migrated
  in ASK-33 through ASK-36.
- Each legacy `skills/kp-issue-<command>/SKILL.md` still contains a near-copy of
  its workflow body (titled `# kp-issue-<command>`, documenting
  `/kp-issue-<command>`, and referring to legacy names).
- Legacy assets still present:
  - `skills/kp-issue-plan/{lib/host-runtime,lib/host-runtime.sh,scripts/script.sh,scripts/zx-import.sh}`
  - `skills/kp-issue-start/{lib/host-runtime,lib/host-runtime.sh,scripts/script.sh}`
  - `skills/kp-issue-finish/{lib/host-runtime,lib/host-runtime.sh,lib/workspace-id-for-path.sh,scripts/script.sh}`
  - `skills/kp-issue-rename/{lib/host-runtime,lib/host-runtime.sh,scripts/script.sh}`
  - `skills/kp-issue-new/scripts/script.sh`
- Canonical assets live once under `skills/kp-issue/{lib,scripts}/`.
- `config.yaml` lists both `kp-issue` and each legacy `kp-issue-<command>` as
  installed.
- Tests fixture the legacy assets:
  `tests/test_host_runtime.py` (adapter parity lists at lines 88-90 and
  1920-1923; legacy script delegation at line 791; vendored adapter loop at
  line 985) and `tests/test_issue_skills.py` (legacy asset existence check at
  lines 659-663).

## Desired Outcome

- Every legacy `kp-issue-<command>` skill remains present, resolves, keeps its
  frontmatter `name` and `description`, and behaves as a thin compatibility
  entry point that sends the caller to `/kp-issue <command>` with the caller's
  inputs preserved.
- No workflow instructions are copied in any legacy `SKILL.md`; it contains only
  frontmatter and redirect guidance.
- No legacy skill directory contains `lib/` or `scripts/`.
- `kp-issue` and its bundled assets do not depend on any legacy skill
  directory, so deleting a legacy directory later cannot break `kp-issue`.
- Tests assert the thin-redirect contract and the absence of legacy assets, and
  no test fixtures removed legacy files.

## Approach

Chosen — **Approach A: thin compatibility redirects.**

- Replace the body of each legacy `SKILL.md` with a short redirect: keep the
  existing frontmatter, state that the skill is a compatibility entry point for
  `/kp-issue <command>`, and direct the agent to load and follow the canonical
  `skills/kp-issue/commands/<command>.md` through the `/kp-issue <command>`
  dispatch with the caller's remaining tokens unchanged.
- Delete the legacy `lib/` and `scripts/` directories.
- Update only the tests that fixture removed legacy copies or assert their
  presence; add coverage that each legacy skill redirects to its canonical
  command and that no legacy directory holds `lib/` or `scripts/`.
- Leave `config.yaml`, `skills/kp-issue/`, and active docs untouched (docs belong
  to ASK-38).

## Scope

- **In**: the five `skills/kp-issue-<command>/SKILL.md` files, removal of their
  bundled `lib/` and `scripts/` directories, and the tests that fixture or
  assert those legacy assets.
- **Out**: `config.yaml` entries, deleting legacy skill directories, canonical
  `skills/kp-issue/` workflows and assets, `docs/` (`AGENTS.md`,
  `docs/host-runtime.md`, `docs/skill-dependencies.md`, `README.md`), historical
  `docs/specs/` records.

## Boundary Candidates

- Legacy redirect entry points (`skills/kp-issue-<command>/SKILL.md`).
- Removal of duplicated legacy runtime and script assets (`lib/`, `scripts/`).
- Test contract for compatibility redirects and absence of duplicated assets.

## Out of Boundary

- Changing any `kp-issue` subcommand behavior, routing, or assets.
- Removing or uninstalling legacy skills from `config.yaml`.
- Documentation cleanup (ASK-38).
- Changing the `docs/specs/` historical records.

## Upstream / Downstream

- **Upstream**: `skills/kp-issue/SKILL.md` dispatcher and
  `skills/kp-issue/commands/{new,plan,start,finish,rename}.md` canonical
  workflows; ASK-33 through ASK-36 migration history.
- **Downstream**: ASK-38 docs/config/tests cleanup and eventual user removal of
  the legacy skill directories; any future deletion must not affect `kp-issue`.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/ASK-33` (dispatcher and consolidated runtime),
  `docs/specs/ASK-34`, `docs/specs/ASK-35`, `docs/specs/ASK-36` (subcommand
  migration; they explicitly leave legacy directories to ASK-37),
  `docs/specs/ASK-38` (repository wiring, docs, tests).

## Constraints

- Preserve each legacy skill's existing frontmatter `name` and `description`
  (and `license`/`metadata` where present).
- Legacy invocation must still resolve and keep the caller's inputs intact when
  forwarding to the canonical subcommand.
- Only Markdown edits and asset deletions in the issue worktree; no new
  runtime, script, or dependency.
- `python3 -m unittest discover -s tests -p 'test_*.py'` must stay green after
  the test fixture updates.
