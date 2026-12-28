# Brief: ASK-36

## Problem

The `kp-issue rename` subcommand is dispatched through
`skills/kp-issue/commands/rename.md`, but that file is a copy of the legacy
`skills/kp-issue-rename/SKILL.md` body. It still tells the agent to invoke the
workflow as `/kp-issue-rename`, is titled `# kp-issue-rename`, and the
behavioral tests still read the legacy skill file and exercise the legacy
adapter and script paths. Running `/kp-issue rename` therefore still points the
operator at the old entrypoint.

## Current State

- ASK-33 added `skills/kp-issue/SKILL.md` (dispatcher), copied the legacy
  instruction bodies into `skills/kp-issue/commands/<command>.md`, and bundled
  the shared runtime under `skills/kp-issue/{lib,scripts}`.
- ASK-34 migrated `new` and `plan` to canonical invocation and paths.
- `commands/rename.md` is titled `# kp-issue-rename`, documents
  `/kp-issue-rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`,
  and references `<skill-directory>/lib/host-runtime` (paths are already
  relative, so only the invocation and title need changing).
- `tests/test_issue_skills.py` (`test_kp_issue_rename_*` and the rename assertions
  in `test_kp_issue_dispatcher_*`) reads `skills/kp-issue-rename/SKILL.md` and
  calls `kp-issue-rename` script wrapper paths.
- `tests/test_host_runtime.py` lines 90 and 1922 reference
  `skills/kp-issue-rename/lib/host-runtime(.sh)`.
- Legacy `skills/kp-issue-rename/` directory, `config.yaml`, and
  `docs/skill-dependencies.md` are untouched by this work and belong to sibling
  issues ASK-37 and ASK-38.

## Desired Outcome

- `skills/kp-issue/commands/rename.md` is the canonical instruction set for
  `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`.
- Every invocation and cross-skill reference in that file uses the unified
  syntax; no legacy `kp-issue-rename` invocation name remains in it.
- Pre-flight verification, conflict checks, non-goals, and stop conditions are
  unchanged.
- Tests that assert the rename contract read `skills/kp-issue/commands/rename.md`
  and assert the new invocation.

## Approach

Copy-level migration, matching ASK-34: edit `commands/rename.md` in place
(title, invocation, any self-references), then retarget the rename tests to the
canonical command file and the `kp-issue` bundled assets. No workflow semantics
change.

## Scope

- **In**: `skills/kp-issue/commands/rename.md`; rename-related tests in
  `tests/test_issue_skills.py` and `tests/test_host_runtime.py`.
- **Out**: legacy `skills/kp-issue-rename/` directory (ASK-37), `config.yaml`,
  `AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`, `README.md`
  (ASK-38), and the `start`/`finish` subcommands (ASK-35).

## Boundary Candidates

- Canonical instruction file: `skills/kp-issue/commands/rename.md`.
- Test retargeting: rename assertions in `tests/test_issue_skills.py` and
  `tests/test_host_runtime.py`.

## Out of Boundary

- Deleting or thinning `skills/kp-issue-rename/` (ASK-37).
- Changing rename behavior, pre-flight checks, conflict handling, or the adapter.
- Updating `config.yaml`, README, or dependency docs (ASK-38).

## Upstream / Downstream

- **Upstream**: ASK-33 dispatcher and bundled runtime under `skills/kp-issue/`;
  ASK-34 pattern for canonical command migration.
- **Downstream**: ASK-37 (thin legacy `kp-issue-rename`), ASK-38 (config and docs).

## Existing Spec Touchpoints

- **Extends**: none. ASK-34 is the pattern reference only.
- **Adjacent**: `docs/specs/ASK-34/` (new/plan migration), `docs/specs/ASK-33/`
  (dispatcher), and the sibling ASK-35 / ASK-37 / ASK-38 work.

## Constraints

- Specs for this repository live under `docs/specs/<KEY>/`, not `.kiro/specs/`.
- No `-y` or auto-approval; each phase requires explicit user approval.
- Tests run with `python3 -m unittest discover -s tests -p 'test_*.py'`.
