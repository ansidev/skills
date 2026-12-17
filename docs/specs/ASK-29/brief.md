# Brief: ASK-29

## Problem

`skills/kp-issue-new/SKILL.md` step 10 (Post-Creation Exit Gate) labels its first
radio option "Start implementation", then routes that answer to `kp-issue-plan`.
The label promises code changes when the action only starts planning, so it
overstates consent and reads as approval to implement.

## Current State

- `skills/kp-issue-new/SKILL.md` lines 43–44 and 48 use "Start implementation"
  as the option label and in the step 11 branch.
- `tests/test_issue_skills.py` line 100 asserts the stale label.
- `docs/skill-dependencies.md` line 382 describes the `kp-issue-plan` dependency
  as the workflow step 11 "Start implementation" path.

## Desired Outcome

- The option is labeled "Start planning" in step 10 and step 11, and its
  description states plainly that it starts planning via `kp-issue-plan`
  (spec in the isolated worktree) and that `kp-issue-start` implements only
  after the user approves.
- `skills/kp-issue-new/SKILL.md` contains no "Start implementation" string.
- The structured question keeps exactly two radio choices, `allowOther: false`,
  no `default`, and the "Not now" branch unchanged.
- Regression test and dependency docs match the new label.

## Approach

Direct, minimal rename across three files (`skills/kp-issue-new/SKILL.md`,
`tests/test_issue_skills.py`, `docs/skill-dependencies.md`) with no behavior
change. Verify the installed copy under `~/.agents/skills/kp-issue-new`
(config.yaml-managed local-repo skill) matches after `skill-manager-cli apply`.

## Scope

- **In**: `skills/kp-issue-new/SKILL.md`, `tests/test_issue_skills.py`,
  `docs/skill-dependencies.md`; sync verification of the installed copy.
- **Out**: behavior/routing changes, worktree or host-runtime logic, ASK-15
  historical spec artifacts, renaming "Not now" or draft-confirmation options.

## Boundary Candidates

- Exit-gate option label and its step 11 routing branch.
- Test assertion for the exit gate.
- Dependency documentation entry for `kp-issue-plan`.

## Out of Boundary

- Any change to what selecting the option invokes.
- Historical `docs/specs/ASK-15/**` spec artifacts.

## Upstream / Downstream

- **Upstream**: Kanpal issue creation workflow (`kp-issue-new`) and the
  `kp-issue-plan` / `kp-issue-start` skills it references.
- **Downstream**: none; no new consumers.

## Existing Spec Touchpoints

- **Extends**: none (ASK-15 is historical and explicitly out of scope).
- **Adjacent**: `docs/specs/ASK-15/**` (original exit-gate spec).

## Constraints

- Preserve the existing frontmatter and Markdown style.
- Keep the exit gate at two options, one `radio` question, `allowOther: false`,
  no `default`, and the prose-follow-up prohibition.
- Full Python test suite (`python3 -m unittest discover -s tests -p 'test_*.py'`)
  must pass.
- Issue text names `skills/docs/skill-dependencies.md`; the actual repository
  path is `docs/skill-dependencies.md`.
