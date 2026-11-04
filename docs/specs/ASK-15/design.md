# Design: enforce structured post-creation implementation decision in kp-issue-new

## Overview

Pure instruction-text hardening. `kp-issue-new` already routed the
implementation decision through `ask_user_question` (ASK-13), but the wording
allowed prose follow-ups. We replace the permissive step 10 wording with an
explicit exit gate that names the only permitted mechanism, the exact options,
and the consequences of a negative or unanswered answer.

## Components

### skills/kp-issue-new/SKILL.md

- Step 10 becomes **Post-Creation Exit Gate (MANDATORY)**:
  - Only `ask_user_question` may carry the implementation decision; prose
    questions are explicitly NON-COMPLIANT.
  - Exactly two choices: "Start implementation" (routes to
    `kp-issue-start <issue-key>`) and "Not now" (no action).
  - Negative / blank / unanswered ⇒ no worktree, no `kp-issue-start`, no host
    binary calls.
- Step 11 ("Handle the Decision") restates both branches with the same
  negative-answer semantics.
- Steps 1–9 (draft confirmation) are untouched.

### tests/test_issue_skills.py

- New test `test_kp_issue_new_post_creation_exit_gate_requires_structured_question`
  asserts the SKILL.md text contains: the exit-gate heading, `ask_user_question`,
  the NON-COMPLIANT marker, both option labels, and the "does NOT start a
  worktree" consequence. Removing any of these fails the suite.

## Error handling

- The negative-answer behavior is unchanged from ASK-13: no implementation, no
  worktree, no host commands.

## Trade-offs

- Text-level regression tests are the established convention in this repo for
  skill-instruction contracts (see the other `kp-issue-*` tests), so we follow
  that instead of introducing a harness for behavior simulation.
