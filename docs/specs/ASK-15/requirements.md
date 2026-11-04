# Requirements: enforce structured post-creation implementation decision in kp-issue-new

## User story

- As an operator creating a Kanpal issue, I want the assistant to request the
  implementation decision through a structured `ask_user_question` call after
  issue creation, so that a negative or unanswered decision can never be
  misread and implementation never starts implicitly.

## Background

- A prior session observed the failure mode: after creating an issue, the
  assistant asked "want to start implementation?" in ordinary prose instead of
  calling `ask_user_question`. Prose questions give the user no structured
  choice surface and are easy to misinterpret as consent.

## Scope

- Only `skills/kp-issue-new/SKILL.md` and the regression tests in
  `tests/test_issue_skills.py`. Issue draft confirmation (workflow steps 5–7)
  is out of scope and must remain unchanged.

## Acceptance criteria (EARS)

1. WHEN an issue has been created and its ID reported, THEN the skill SHALL
   contain an explicit, mandatory "Post-Creation Exit Gate" step that requires
   the implementation decision to be requested via the `ask_user_question`
   tool only.
2. WHEN the exit gate question is posed, THEN the structured options SHALL be
   exactly "Start implementation" and "Not now".
3. WHEN the assistant asks about implementation in ordinary response prose,
   THEN the skill SHALL label that behavior NON-COMPLIANT.
4. WHEN the user answers "Not now", gives a blank answer, or does not answer,
   THEN implementation SHALL NOT start: no worktree, no `kp-issue-start`, no
   host binary calls.
5. WHEN the user explicitly selects "Start implementation" in the structured
   answer, THEN the skill SHALL route to `kp-issue-start <issue-key>`.
6. WHEN the skill changes, THEN a regression test SHALL verify the exit gate
   text exists and fails if the structured-question requirement is removed.

## Constraints

- Preserve existing frontmatter keys, naming style, and the draft-confirmation
  workflow (steps 5–7) exactly as they are.
- No host-runtime or script changes; this is a skill-instruction change plus a
  test.
