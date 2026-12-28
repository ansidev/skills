# ASK-29 — Design

## Overview

Rename the first Post-Creation Exit Gate option in the `kp-issue-new` skill from
"Start implementation" to "Start planning" and align the description, the
regression test, and the skill-dependency documentation. Routing is unchanged:
the selected label still invokes `kp-issue-plan <issue-key>` only.

## Architecture

No code path changes. The work is a text edit in one skill document plus its
test and documentation references:

- `skills/kp-issue-new/SKILL.md` step 10: the first bullet becomes
  `"Start planning" — begin planning via kp-issue-plan <issue-key>`; its
  description states the spec is prepared in the isolated worktree and that
  `kp-issue-start <issue-key>` implements only after the user approves. The
  second bullet (`"Not now"`), question type `radio`, `allowOther: false`,
  omitted `default`, and the non-compliance rules stay untouched.
- `skills/kp-issue-new/SKILL.md` step 11: the explicit-selection branch names
  `"Start planning"` as the trigger string.
- `tests/test_issue_skills.py`: the exit-gate test asserts `"Start planning"`,
  keeps the `"Not now"` and `"does NOT start a worktree"` assertions, and
  asserts `"Start implementation"` is absent from the skill text.
- `docs/skill-dependencies.md`: the `kp-issue-plan` dependency bullet describes
  the workflow step 11 "Start planning" path.

## Boundary Commitments

- Owns the exit-gate label, its description, the step 11 branch text, the
  regression assertion, and the dependency-doc phrase.
- Does not own routing, worktree creation, host-runtime behavior, or the
  `kp-issue-plan` / `kp-issue-start` skills.

## Out of Boundary

- `docs/specs/ASK-15/**` historical spec artifacts stay unchanged.
- Draft-confirmation options (steps 5–7) and the "Not now" branch stay unchanged.
- `config.yaml` is not modified.

## Allowed Dependencies

- Existing `kanpal` MCP tools and `ask_user_question` referenced by the skill
  text (usage unchanged).
- `skill-manager-cli apply` for copy-sync verification only.

## Revalidation Triggers

- A change to what the option invokes (e.g. routing to `kp-issue-start`).
- A change to option count, question type, `allowOther`, or `default`.
- A rename of `kp-issue-plan` or `kp-issue-start`.

## File Structure Plan

- `skills/kp-issue-new/SKILL.md` (modify): exit-gate label and description in
  step 10; matching branch name in step 11.
- `tests/test_issue_skills.py` (modify): exit-gate regression assertion.
- `docs/skill-dependencies.md` (modify): `kp-issue-plan` dependency phrase.
- `.kiro/specs/ASK-29/**` (create): this specification set.

## Components and interfaces

No interfaces change. The skill is prose instructions; the test reads the file
text directly.

## Error handling

- If `skill-manager-cli apply` fails or the installed copy under
  `~/.agents/skills/kp-issue-new/SKILL.md` differs after apply, report the
  mismatch and stop rather than editing installed paths manually.

## Testing strategy

- Update the focused regression so it fails against the current wording
  (asserts `"Start planning"`, absence of `"Start implementation"`) and passes
  after the skill edit.
- Run `tests/test_issue_skills.py`, then the full suite
  `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Run `skill-manager-cli apply --dry-run`, then `skill-manager-cli apply`, and
  diff the installed copy against the repository file.

## Requirements traceability

- 1.1 → step 10 option labels, `radio`, `allowOther: false`, no `default`.
- 1.2 → step 10 `"Start planning"` description content.
- 1.3 → no `"Start implementation"` string in `skills/kp-issue-new/SKILL.md`.
- 1.4 → existing non-compliance / prose prohibition paragraph preserved.
- 2.1 → step 11 branch invokes `kp-issue-plan` only.
- 2.2 → step 11 "any other outcome" branch unchanged.
- 2.3 → "Not now" bullet and steps 5–7 untouched.
- 3.1 → `tests/test_issue_skills.py` assertion plus full suite pass.
- 3.2 → `docs/skill-dependencies.md` `kp-issue-plan` bullet.
- 4.1 → no routing/worktree/host-runtime edits.
- 4.2 → `docs/specs/ASK-15/**` untouched.
- 4.3 → installed copy sync check after `skill-manager-cli apply`.
