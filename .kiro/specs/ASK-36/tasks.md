# Implementation Plan: ASK-36

- [x] 1. Migrate the canonical rename instructions
- [x] 1.1 Update `skills/kp-issue/commands/rename.md` title and invocation
  - Change the title to `# kp-issue rename`
  - Change the invocation line to `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`
  - Update any `kp-issue-rename` self-references in the body
  - Done when `grep -n "kp-issue-rename" skills/kp-issue/commands/rename.md` returns no matches
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 2.3_
  - _Boundary: skills/kp-issue/commands/rename.md_

- [x] 1.2 Verify preserved rules in the canonical rename instructions
  - Confirm the argument parsing, pre-flight order, conflict checks, report template, and non-goals still match the legacy wording
  - Done when the legacy and canonical bodies differ only in invocation, title, and self-references
  - _Requirements: 1.3, 4.1, 4.2, 4.3_
  - _Boundary: skills/kp-issue/commands/rename.md_
  - _Depends: 1.1_

- [x] 2. Retarget the rename tests
- [x] 2.1 Retarget document contract tests to `commands/rename.md`
  - In `tests/test_issue_skills.py`, `test_kp_issue_rename_skill_document_contract`, `_stop_conditions`, `_non_goals`, and `_has_no_direct_host_invocations` read `skills/kp-issue/commands/rename.md`
  - Assert the `/kp-issue rename --from <old-key> --to <new-key> ...` invocation
  - Done when those tests pass against the canonical file
  - _Requirements: 3.1, 3.2_
  - _Boundary: tests/test_issue_skills.py_
  - _Depends: 1.1_

- [x] 2.2 Retarget wrapper tests to the `kp-issue` bundled script
  - `test_kp_issue_rename_wrapper_*` run `skills/kp-issue/scripts/script.sh` with the `workspace-get`, `workspace-rename`, `worktree-rename`, `bogus`, and `detect` ops
  - Done when the wrapper tests pass and the rejection message lists the rename ops
  - _Requirements: 2.2, 3.3_
  - _Boundary: tests/test_issue_skills.py_

- [x] 2.3 Point the host-runtime rename entrypoint at the `kp-issue` adapter
  - In `tests/test_host_runtime.py`, add `skills/kp-issue/lib/host-runtime` to the `detect` adapter list and keep the legacy rename copy until ASK-37
  - Add `skills/kp-issue/lib/host-runtime.sh` to the byte-identity copy list
  - Done when the `detect` test reports `runtime: "outside"` for the `kp-issue` adapter and the byte-identity test passes
  - _Requirements: 2.1, 3.3, 3.4_
  - _Boundary: tests/test_host_runtime.py_

- [x] 3. Verify the migration
- [x] 3.1 Run the full test suite once after the last edit
  - Run `python3 -m unittest discover -s tests -p 'test_*.py'`
  - Done when the suite exits 0 and the rename-related assertions pass
  - _Requirements: 3.4, 4.1, 4.2, 4.3_
  - _Depends: 2.1, 2.2, 2.3_

- [x] 3.2 Confirm scope containment
  - `git status --short` shows changes only in `skills/kp-issue/commands/rename.md`, `tests/test_issue_skills.py`, `tests/test_host_runtime.py`, and `.kiro/specs/ASK-36/`
  - Done when no change touches `skills/kp-issue-rename/`, `config.yaml`, `AGENTS.md`, `docs/skill-dependencies.md`, or `README.md`
  - _Requirements: 5.1, 5.2_
  - _Depends: 3.1_
