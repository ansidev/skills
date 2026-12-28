# Implementation Plan

## Task Format Template

- [ ] {{NUMBER}}.{{PARALLEL_MARK}} {{TASK_DESCRIPTION}}
  - {{DETAIL_ITEM_1}}
  - {{OBSERVABLE_COMPLETION_ITEM}}
  - _Boundary: {{COMPONENT_NAMES}}_
  - _Requirements: {{REQUIREMENT_IDS}}_

---

- [x] 1. Update kp-issue command files to the .kiro specification layout
- [x] 1.1 (P) Update `skills/kp-issue/commands/plan.md` to the .kiro layout
  - Step 5 item 4: change the discovery-read paths to `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md`.
  - Step 5: add the opportunistic migration rule — when the issue's spec is found under `docs/specs/`, move it to `.kiro/specs/` with `git mv` inside the issue worktree (preserve the folder name) before use; on failure stop and report rather than continuing with the legacy path.
  - Step 7: require `brief.md`, `spec.json`, `requirements.md`, `design.md`, and `tasks.md` under `.kiro/specs/<feature>/`; keep every approval-metadata bullet and all `### N.` section headings unchanged so contract tests still slice correctly.
  - Observable completion: `grep -n "docs/specs\|docs/steering" skills/kp-issue/commands/plan.md` returns matches only inside the migration-rule wording that names the legacy path, and `.kiro/specs`/`.kiro/steering` appear in steps 5 and 7.
  - _Boundary: plan.md_
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 4.1, 4.2_

- [x] 1.2 (P) Update `skills/kp-issue/commands/start.md` spec handoff to the .kiro layout
  - Step 8 "Specification handoff": change `docs/specs/<feature>/` to `.kiro/specs/<feature>/` in the locate-the-approved-spec instruction.
  - Preserve verbatim the unambiguous-match rule, the stop-and-ask behavior on zero or multiple candidates, and the three `approvals.*.approved` checks.
  - Observable completion: `grep -n "docs/specs" skills/kp-issue/commands/start.md` returns no matches, and `.kiro/specs/<feature>/` appears in step 8.
  - _Boundary: start.md_
  - _Requirements: 3.1, 3.2_

- [x] 2. Verify contract tests and path references
- [x] 2.1 Run the repository verification for the changed files
  - Run `python3 -m unittest discover -s tests` inside the issue worktree; all tests pass with no edits to `tests/`.
  - Run a final `grep` over `skills/kp-issue/commands/plan.md` and `start.md` confirming no stray `docs/specs`/`docs/steering` references remain outside the migration rule.
  - Observable completion: unittest suite exits 0 and the grep evidence is clean.
  - _Depends: 1.1, 1.2_
  - _Requirements: 5.1_
