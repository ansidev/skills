# ASK-21 — Tasks

- [x] 1. Implement reuse detection
  - Add a JSON parser helper for `herdr agent list` that returns the first
    idle/done Pi pane in the requested workspace and worktree context.
  - Return the `reuse` strategy envelope without calling `herdr agent start`.
  - _Requirements: 1, 2_

- [x] 2. Implement fallback pane creation
  - Detect pane-busy launch diagnostics.
  - Split a second no-focus shell pane in the same workspace, parse the new
    pane id, and launch Pi there.
  - Return the `fallback` envelope with both pane ids.
  - _Requirements: 3, 4, 5, 6_

- [x] 3. Harden failure reporting
  - Report split or second-launch failures as one `AGENT_START_FAILED`
    envelope with redacted diagnostics naming the failed stage.
  - Keep non-busy launch failures on the existing single-attempt path.
  - _Requirements: 7, 8_

- [x] 4. Mirror the adapter in vendored skill copies
  - Apply the same helpers and `hr_agent_start_tui` behavior to
    `skills/kp-issue-start/lib/host-runtime.sh` and
    `skills/kp-issue-finish/lib/host-runtime.sh`.
  - _Requirements: 1–8_

- [x] 5. Add contract tests
  - Cover reuse, fallback, and double-failure paths with a stubbed `herdr`
    binary and call-log assertions.
  - Verify no duplicate launch and no focus-stealing flags.
  - _Requirements: 1–8_

- [x] 6. Update documentation and validate
  - Document the strategies and fallback command in `docs/host-runtime.md`.
  - Run the focused and full Python suites.
  - Commit only issue-relevant files and move ASK-21 to `in-review`.
