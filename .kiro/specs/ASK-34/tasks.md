# Implementation Plan — ASK-34

- [x] 1. Migrate canonical new and plan command instructions
- [x] 1.1 (P) Migrate `commands/new.md` to unified syntax
  - Add an explicit `Invocation: /kp-issue new <inputs>` line near the top.
  - Rename legacy handoffs in Rule 2, Step 10, and Step 11 to `kp-issue plan <issue-key>` and `kp-issue start <issue-key>`; keep `<skill-directory>/lib/host-runtime`.
  - Preserve all existing rules, Inputs, Workflow steps, draft confirmation, post-creation exit gate, and stop conditions.
  - Done when `skills/kp-issue/commands/new.md` contains no `kp-issue-new`, `kp-issue-plan`, or `kp-issue-start` tokens and still contains the preserved gate markers.
  - _Boundary: NewCommandInstructions_
  - _Requirements: 1.1, 1.3, 2.1, 2.2, 3.1, 3.3_

- [x] 1.2 (P) Migrate `commands/plan.md` to unified syntax
  - Retitle `# kp-issue-plan` to `# kp-issue plan`; update opening, Arguments, and Inputs to `/kp-issue plan <issue-key>` and "token immediately following `/kp-issue plan`".
  - Update Rule 9 and Step 8.5 question, options, and fallback to `kp-issue start <issue-key>`; update Step 3 launcher arguments for `herdr-tui` and `herdr-desktop` to `'/skill:kp-issue plan <issue-key>'`.
  - Keep `<skill-directory>/lib/host-runtime` and `<skill-directory>/scripts/zx-import.sh`; preserve `planning-context` routing, `--no-reuse`, revalidation, approval gates, and stop conditions.
  - Done when `skills/kp-issue/commands/plan.md` contains no `kp-issue-plan` or `kp-issue-start` tokens and retains all preserved markers.
  - _Boundary: PlanCommandInstructions_
  - _Requirements: 1.2, 1.4, 2.1, 2.3, 2.4, 3.1, 3.2, 3.3_

- [x] 2. Migrate behavioral tests for the moved workflows
- [x] 2.1 Update new and plan tests in `tests/test_issue_skills.py`
  - Point new tests at `skills/kp-issue/commands/new.md` and plan tests at `skills/kp-issue/commands/plan.md`.
  - Point plan adapter tests (`test_kp_issue_plan_vendored_adapter_exposes_planning_context`, `test_kp_issue_plan_tui_current_context_matches_caller_pane`) at the `kp-issue` adapter via `runtime_result("kp-issue", ...)`.
  - Assert unified invocation, handoff, and launcher strings; absence of legacy names (`kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, `/skill:kp-issue-plan`); and absence of legacy asset-path patterns (`skills/kp-issue-new/...`, `skills/kp-issue-plan/...`, `<skill-directory>/../kp-issue-*/...`) in the migrated command files.
  - Assert the migrated command files retain the bundled `<skill-directory>/lib/host-runtime` (new and plan) and `<skill-directory>/scripts/zx-import.sh` (plan) references.
  - Preserve existing routing, reuse, revalidation, and exit-gate assertions; leave unrelated legacy-layout assertions unchanged.
  - Done when the new/plan tests read the canonical command files, exercise the `kp-issue` adapter, assert the bundled asset references and legacy-reference absence, and pass.
  - _Boundary: BehavioralTests_
  - _Depends: 1.1, 1.2_
  - _Requirements: 4.1, 4.2, 3.1, 3.2, 3.3_

- [x] 2.2 Update `tests/test_kp_issue_plan_zoxide.py` script path
  - Point `SCRIPT` at `skills/kp-issue/scripts/zx-import.sh` and keep existing pruning and failure behavior assertions.
  - Done when the zoxide tests execute the shared importer and pass.
  - _Boundary: BehavioralTests_
  - _Depends: 2.1_
  - _Requirements: 4.3_

- [x] 3. Verify migrated workflows and suite
  - Run the affected modules (`tests/test_issue_skills.py`, `tests/test_kp_issue_plan_zoxide.py`) and then `python3 -m unittest discover -s tests -p 'test_*.py'`.
  - Confirm no spec file was written outside `.kiro/specs/ASK-34/` and legacy skill directories, `config.yaml`, and docs are unchanged.
  - Done when both affected modules and the full suite pass with fresh output.
  - _Boundary: BehavioralTests_
  - _Depends: 2.1, 2.2_
  - _Requirements: 4.4_
