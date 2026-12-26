# Implementation Plan

- [x] 1. Complete the portable `kp-issue` agent contract
- [x] 1.1 Implement and verify invocation guidance, legacy uninstallation, confirmation behavior, aliases, and their contract tests
  - Document Codex `$kp-issue`, OpenCode `@kp-issue`, common `/kp-issue`, and Pi/omp `/skill:kp-issue`; require the agent skill mechanism, not shell execution.
  - Mark all five legacy config entries `uninstalled` and remove their five local skill directories.
  - Apply the portable `ask_user_question` multiple-choice contract to every confirmation: recommended option first with a description beginning `Recommended:` and a reason, plus Other. Preserve explicit-consent and finish `AUTO_YES` behavior.
  - Add finish `-i`/`-b` aliases while preserving argument order, missing-input behavior, and the `--cancel` base exception.
  - Isolate the no-marker host-detection test by removing inherited `TERM_PROGRAM`, `TERN_PANE`, `TERN_EXE`, `HC_TERMINAL_ID`, and `HC_TERMINAL_SOCKET` values from the child environment only; assert the documented `unknown`/`DETECT_FAILED` result and do not change production runtime behavior.
  - Update `docs/skill-dependencies.md` to list only the 11 remaining local skills and keep command dependencies under the unified `kp-issue` entry.
  - Add or update focused assertions in `tests/test_issue_skills.py` and `tests/test_host_runtime.py` for invocation, uninstalled names, absent directories, inventory count, confirmation gates, aliases, and dynamic host-runtime scanning.
  - Observable completion: focused assertions, the scoped issue-skill class, and `python3 -m unittest discover -s tests -p 'test_*.py'` all pass.
  - _Boundary: Skill invocation contract, Legacy removal contract, Confirmation contract, Finish argument contract, Skill contract tests, Host-runtime contract tests_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 4.1, 4.2, 4.3, 4.4_

## Implementation Notes
- The five legacy command names remain in config as `uninstalled`; no local skill directories or dependency rows should exist for them.
- The no-marker host-detection test must remove host-detection variables only from its child process environment, then assert `unknown`/`DETECT_FAILED`; production adapter detection remains unchanged.
- The scoped class is red until all contract changes land together, so use focused checks during implementation and run the full class after the complete integrated task.
