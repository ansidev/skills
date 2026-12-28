# Tasks: enforce structured post-creation implementation decision in kp-issue-new

1. [x] Write the spec (requirements, design, tasks) under `.kiro/specs/ASK-15/`.
2. [x] Harden `skills/kp-issue-new/SKILL.md` steps 10–11 into the mandatory
       Post-Creation Exit Gate (ask_user_question only; exactly "Start
       implementation" / "Not now"; NON-COMPLIANT prose; negative/unanswered ⇒
       no worktree, no kp-issue-start, no host calls).
3. [x] Add regression test `test_kp_issue_new_post_creation_exit_gate_requires_structured_question`
       to `tests/test_issue_skills.py`.
4. [x] Run `python3 -m unittest tests/test_issue_skills.py -v` and confirm the
       full suite passes.
5. [x] Stage only `skills/kp-issue-new/SKILL.md`, `tests/test_issue_skills.py`,
       and `.kiro/specs/ASK-15/`; commit locally (no push).
6. [ ] Set issue ASK-15 status to `in-review` via `kanpal_update_issue`.
