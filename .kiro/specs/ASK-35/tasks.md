# Implementation Plan — ASK-35

- [x] 1. Migrate canonical start and finish command instructions
- [x] 1.1 (P) Migrate `commands/start.md` to unified syntax
  - Retitle `# kp-issue-start` to `# kp-issue start`; add an `## Arguments` section with `Invocation: /kp-issue start <issue-key>` and first-positional-token issue key parsing.
  - Update the managed host automation launcher arguments for `herdr-tui` and `herdr-desktop` to `'/skill:kp-issue start <issue-key>'`.
  - Rename sibling references: Rule 4 to `kp-issue finish`, Instruction 8 to `kp-issue plan`, automation step 3 to `kp-issue finish <issue-key>`; keep `<skill-directory>/lib/host-runtime`.
  - Preserve all rules, worktree gate, skill selection policy, specification handoff, status transitions, and stop conditions.
  - Done when `skills/kp-issue/commands/start.md` contains the unified invocation and launcher strings, keeps `<skill-directory>/lib/host-runtime`, and contains no `kp-issue-start`, `kp-issue-finish`, or `/skill:kp-issue-start` tokens.
  - _Boundary: StartCommandInstructions_
  - _Requirements: 1.1, 1.3, 2.1, 2.2, 2.3, 3.1, 3.3_

- [x] 1.2 (P) Migrate `commands/finish.md` to unified syntax
  - Retitle `# kp-issue-finish` to `# kp-issue finish`; update the invocation line to `/kp-issue finish --issue <issue-key> --base <base-branch> [--cancel] [-y]`.
  - Replace Rule 4's `skills/lib/host-runtime` with `<skill-directory>/lib/host-runtime`; keep `<skill-directory>/lib/host-runtime` in all workflow steps.
  - Rename the commit-example sibling reference `kp-issue-start skill` to `kp-issue start`.
  - Keep `.kp-issue-finish.json` unchanged and preserve all argument parsing, closeout checklist, terminal-status verification, cancel flow, merge workflow, knowledge review gate, lessons learned, and report format content.
  - Done when `skills/kp-issue/commands/finish.md` uses the unified invocation and adapter path, keeps `.kp-issue-finish.json`, and contains no legacy skill references or legacy asset paths.
  - _Boundary: FinishCommandInstructions_
  - _Requirements: 1.2, 1.4, 2.1, 2.4, 3.1, 3.2, 3.3_

- [x] 2. Migrate behavioral tests for the moved workflows
- [x] 2.1 Update start and finish tests in `tests/test_issue_skills.py` and `tests/test_host_runtime.py`
  - Point start tests at `skills/kp-issue/commands/start.md` and finish tests at `skills/kp-issue/commands/finish.md`; assert the unified invocation, launcher, and sibling strings and the preserved gate/checklist/knowledge/report markers.
  - Execute `kp-issue` assets via `script_result("kp-issue", ...)` and `runtime_result("kp-issue", ...)` for start/finish adapter and script behavior; assert `<skill-directory>/lib/host-runtime`, absence of `skills/lib/host-runtime` and legacy asset paths, and presence of `skills/kp-issue/lib/workspace-id-for-path.sh`.
  - Assert legacy skill references are absent from both command files while `.kp-issue-finish.json` is still present; update the `tests/test_host_runtime.py` prompt sample to `/kp-issue start ASK-3`.
  - Done when both test modules read the canonical command files, exercise the `kp-issue` assets, assert unified syntax and legacy absence, and pass.
  - _Boundary: BehavioralTests_
  - _Depends: 1.1, 1.2_
  - _Requirements: 3.4, 4.1, 4.2, 4.3_

- [x] 3. Verify migrated workflows and suite
  - Run `python3 -m unittest tests.test_issue_skills tests.test_host_runtime` and then `python3 -m unittest discover -s tests -p 'test_*.py'`.
  - Confirm no spec file was written outside `.kiro/specs/ASK-35/` and legacy skill directories, `config.yaml`, and docs are unchanged.
  - Done when both affected modules and the full suite pass with fresh output.
  - _Boundary: BehavioralTests_
  - _Depends: 2.1_
  - _Requirements: 4.4_
