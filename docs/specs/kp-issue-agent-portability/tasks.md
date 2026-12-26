# Implementation Plan

- [ ] 1. Complete the portable `kp-issue` agent contract
- [x] 1.1 Implement and verify invocation guidance, configured redirects, confirmation behavior, aliases, and their contract tests
  - Document Codex `$kp-issue`, OpenCode `@kp-issue`, common `/kp-issue`, and Pi/omp `/skill:kp-issue`; require the agent skill mechanism, not shell execution.
  - Restore all five config-installed legacy skill names as thin redirects with tested frontmatter, unchanged token forwarding, and no adapter or script copies.
  - Apply the portable `ask_user_question` multiple-choice contract to every confirmation: recommended option first with a description beginning `Recommended:` and a reason, plus Other. Preserve explicit-consent and finish `AUTO_YES` behavior.
  - Add finish `-i`/`-b` aliases while preserving argument order, missing-input behavior, and the `--cancel` base exception.
  - Isolate the no-marker host-detection test by removing inherited `TERM_PROGRAM`, `TERN_PANE`, `TERN_EXE`, `HC_TERMINAL_ID`, and `HC_TERMINAL_SOCKET` values from the child environment only; assert the documented `unknown`/`DETECT_FAILED` result and do not change production runtime behavior.
  - Add or update focused contract assertions for each area.
  - Observable completion: the focused assertions pass and `python3 -m unittest tests.test_issue_skills.IssueSkillBehaviorTests` exits 0.
  - _Boundary: Skill invocation contract, Legacy compatibility contract, Confirmation contract, Finish argument contract, Skill contract tests_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 4.1, 4.2, 4.3, 4.4_

## Implementation Notes
- The five legacy entrypoints are already configured as installed and included in the 16-skill dependency inventory; preserve them as thin redirects with no duplicated runtime assets.
- The no-marker host-detection test must remove host-detection variables only from its child process environment, then assert `unknown`/`DETECT_FAILED`; production adapter detection remains unchanged.
- The scoped class is red until all contract changes land together, so use focused checks during implementation and run the full class after the complete integrated task.
