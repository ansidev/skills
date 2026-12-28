# Brief: kp-issue-kiro-layout

## Problem
`kp-issue` planning and implementation handoff still point at the legacy `docs/specs/` + `docs/steering/` layout, while the kiro-* skill family now creates and reads specifications under `.kiro/specs/<feature>/` and `.kiro/steering/`. Planning an issue today produces a brief that spec-init cannot find, and start cannot locate the approved spec.

## Current State
- `skills/kp-issue/commands/plan.md` step 5 reads discovery output from `docs/specs/<feature>/brief.md` and `docs/steering/roadmap.md`; step 7 verifies spec files under `docs/specs/`.
- `skills/kp-issue/commands/start.md` step 8 locates the approved spec under `docs/specs/<feature>/` via `spec.json` `approvals.tasks.approved`.
- `skills/kp-issue/commands/rename.md` also references `docs/specs/` extensively; explicitly out of scope per issue decision — specs under `.kiro/specs/` will not be found by rename until a follow-up.
- 20+ completed specs remain under `docs/specs/` in this repo; kiro-* skills write new specs to `.kiro/specs/` (verified in `kiro-spec-init` and `kiro-discovery` sources).
- `tests/test_issue_skills.py` asserts contract structure (section gates, invocation strings), not spec path literals — low breakage risk, but verify after edits.

## Desired Outcome
- `plan.md` reads discovery output from `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md`, and step 7 verification requires spec files under `.kiro/specs/<feature>/`.
- `start.md` step 8 locates the approved spec under `.kiro/specs/<feature>/` via `spec.json` `approvals.tasks.approved`.
- When planning encounters a spec still under `docs/specs/`, it is moved to `.kiro/specs/` with `git mv` inside the issue worktree before use.
- `python3 -m unittest discover -s tests` passes.

## Approach
Edit the two command files' path references, add the opportunistic migration rule to plan.md's verification/usage steps, and run the repository unittest suite. No behavior change to worktree/agent lifecycle; documentation-contract change only.

## Scope
- **In**: `skills/kp-issue/commands/plan.md`, `skills/kp-issue/commands/start.md`, opportunistic `docs/specs/` → `.kiro/specs/` migration rule, unittest verification.
- **Out**: `rename.md` path updates (explicitly excluded; known follow-up gap), bulk migration of the 20+ existing `docs/specs/` folders, changes to kiro-* skills themselves, host-runtime or Kanpal changes.

## Boundary Candidates
- Path references and verification rules inside `plan.md`.
- Spec-location rule inside `start.md`.
- Contract-test compatibility in `tests/`.

## Out of Boundary
- `rename.md` spec-folder logic (deferred; will need its own issue before renaming kiro-layout specs).
- Migrating historical specs not encountered by planning.

## Upstream / Downstream
- **Upstream**: kiro-discovery / kiro-spec-init / kiro-spec-* layout (`.kiro/specs/`, `.kiro/steering/`).
- **Downstream**: every `/kp-issue plan` and `/kp-issue start` invocation; `rename.md` consumers (gap noted above).

## Existing Spec Touchpoints
- **Extends**: none.
- **Adjacent**: `docs/specs/kp-issue-agent-portability` (owns kp-issue command guidance, completed), `docs/specs/issue-planning-recursion` (owns plan.md recursion behavior, completed).

## Constraints
- Preserve existing frontmatter-free Markdown command-file style; keep every confirmation gate wording intact (contract tests assert on it).
- Worktree branch must remain `ASK-46`; all edits inside this worktree.
- Verification: `python3 -m unittest discover -s tests`.
