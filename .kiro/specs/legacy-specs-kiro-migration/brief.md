# Brief: legacy-specs-kiro-migration

## Problem
The repository still keeps 28 historical specification folders under `docs/specs/`, while the canonical Kiro layout used by `kiro-*` and the updated `kp-issue` plan/start workflow is `.kiro/specs/<feature>/`. Leaving the legacy tree in place keeps two spec locations alive and forces every consumer to know which one is current.

## Current State
- `docs/specs/` contains 28 folders: 15 kiro-era folders with `spec.json` plus `brief.md`/`requirements.md`/`design.md`/`tasks.md` (and usually `research.md`), and 13 older folders with only `requirements.md`, `design.md`, and `tasks.md`.
- `.kiro/specs/` currently contains only `kp-issue-kiro-layout/`; there are no destination name collisions.
- `docs/steering/` and `.kiro/steering/` do not exist, so there are no steering files to move.
- `skills/kp-issue/commands/plan.md` already writes/verifies specs under `.kiro/specs/` and retains an opportunistic `docs/specs/` → `.kiro/specs/` migration rule; `skills/kp-issue/commands/start.md` already looks up approved specs under `.kiro/specs/`.
- `skills/kp-issue/commands/rename.md` still resolves and propagates spec folders under `docs/specs/`; `.kiro/specs/kp-issue-kiro-layout` explicitly deferred that follow-up.
- Legacy spec docs contain 101 `docs/specs/<folder>` mentions: 38 self-references, 61 references to other existing spec folders, and 2 references to missing folders (`ASK-38`, `retired-spec-dependency-cleanup`).

## Desired Outcome
- Every safely movable `docs/specs/*` folder is relocated to `.kiro/specs/<same-folder-name>/` with `git mv`, preserving git history and file bytes.
- `docs/specs/` is empty or removed after the migration; `.kiro/specs/` is the only spec tree.
- Path references inside moved spec docs are updated only where they point at that same moved folder's old location; historical narrative, cross-spec references, and references to missing/non-moved folders remain unchanged.
- Any folder that cannot be moved or safely verified is explicitly skipped/deferred and reported, not silently left ambiguous.

## Approach
Bulk-preserve migration: inventory the 28 folders, pre-check each destination, run `git mv docs/specs/<folder> .kiro/specs/<folder>` per folder, then apply the narrow self-reference path updates inside the moved docs and verify with repository checks plus `git log --follow` evidence.

## Scope
- **In**: all 28 `docs/specs/*` folders, `git mv` preservation, narrow self-referential `docs/specs/<same-folder>` → `.kiro/specs/<same-folder>` updates inside moved docs, skip/defer handling for unsafe folders, and migration verification.
- **Out**: `skills/kp-issue/commands/rename.md` updates, `spec.json` schema normalization (`name` vs `feature_name`), adding missing `spec.json`/`brief.md`/`research.md`, rewriting historical narrative or cross-spec references, `docs/settings/templates/specs/`, Kanpal/worktree/host-runtime behavior, and changes to `kp-issue` plan/start commands.

## Boundary Candidates
- Migration inventory and per-folder safety classification.
- `git mv` execution and destination collision handling.
- Narrow self-reference updates inside moved markdown files.
- Post-migration verification and skip/defer reporting.

## Out of Boundary
- Making every moved folder a fully valid kiro spec (no synthetic `spec.json` generation).
- Fixing `rename.md` for `.kiro/specs/` (known follow-up gap).
- Updating references in `skills/`, `tests/`, `config.yaml`, hooks, or repo docs; the only live non-spec `docs/specs/` contract found is `rename.md`, which is deferred.
- Rewriting stale historical statements such as "Specs live under `docs/specs/<KEY>/`" inside moved documents.

## Upstream / Downstream
- **Upstream**: `kp-issue-kiro-layout` (landed canonical `.kiro/specs/` layout for plan/start), `kiro-discovery` / `kiro-spec-*` layout conventions.
- **Downstream**: future `kp-issue plan`/`start` runs, `kp-issue rename` consumers (still blocked on the deferred `rename.md` follow-up), and anyone browsing historical specs under `.kiro/specs/`.

## Existing Spec Touchpoints
- **Extends**: none.
- **Adjacent**: `.kiro/specs/kp-issue-kiro-layout` (introduced `.kiro` layout and explicitly deferred bulk migration), `docs/specs/skill-dependencies` (incomplete tasks approval; still a historical folder to move), `docs/specs/kp-issue-agent-portability` (owns kp-issue command guidance).

## Constraints
- Preserve git history via `git mv`; do not copy/delete-and-recreate folders.
- Do not overwrite existing `.kiro/specs/<folder>` destinations; stop or defer on collision.
- Keep moved file contents byte-identical except for approved self-referential path updates.
- Verification evidence should include `python3 -m unittest discover -s tests -p 'test_*.py'`, a repo-wide `docs/specs` reference sweep, and `git log --follow` checks for representative moved folders.
