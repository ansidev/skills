# ASK-29 — Tasks

- [ ] 1. Update the `kp-issue-new` exit-gate wording
  - _Boundary: kp-issue-new skill document_
  - Rename the first exit-gate bullet in step 10 to `"Start planning"` with a description stating it starts planning via `kp-issue-plan <issue-key>` (spec prepared in the isolated worktree) and `kp-issue-start <issue-key>` implements only after the user approves.
  - Rename the matching trigger string in the step 11 branch to `"Start planning"`.
  - Leave the `"Not now"` bullet, `radio` type, `allowOther: false`, omitted `default`, and the prose-prohibition rules unchanged.
  - Done when `skills/kp-issue-new/SKILL.md` contains no `"Start implementation"` string and both steps use `"Start planning"`.
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 4.1, 4.2_

- [ ] 2. Update the exit-gate regression test
  - _Boundary: tests/test_issue_skills.py regression assertions_
  - _Depends: 1_
  - In `test_kp_issue_new_post_creation_exit_gate_requires_structured_question`, assert `"Start planning"` and assert `"Start implementation"` is absent from the skill text; keep the `"Not now"` and `"does NOT start a worktree"` assertions.
  - Done when the focused test passes and fails if the old label returns.
  - _Requirements: 3.1, 1.1, 1.3_

- [ ] 3. Update the dependency documentation
  - _Boundary: docs/skill-dependencies.md dependency entry_
  - Change the `kp-issue-plan` bullet under `kp-issue-new` to describe the workflow step 11 "Start planning" path; keep the `kp-issue-start` bullet wording consistent.
  - Done when `docs/skill-dependencies.md` no longer contains `"Start implementation"` and refers to the "Start planning" path.
  - _Requirements: 3.2, 4.1_

- [ ] 4. Verify and sync the installed copy
  - _Boundary: verification and skill-manager sync check_
  - _Depends: 1, 2, 3_
  - Run `tests/test_issue_skills.py` and the full suite `python3 -m unittest discover -s tests -p 'test_*.py'`.
  - Run `skill-manager-cli apply --dry-run`, then `skill-manager-cli apply`, and diff `~/.agents/skills/kp-issue-new/SKILL.md` against `skills/kp-issue-new/SKILL.md`.
  - Done when the full suite passes, apply reports no errors, the diff is empty, and `git grep "Start implementation" -- skills docs/skill-dependencies.md tests` returns nothing.
  - _Requirements: 3.1, 4.3, 4.1_
