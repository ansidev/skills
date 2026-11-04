# Tasks — ASK-16: Workspace lookup lifecycle

- [ ] 1. Define explicit host workspace lookup states
  - Add `workspace-lookup` routing and runtime-specific lookup helpers in `skills/lib/host-runtime.sh`.
  - Return `found`, `not_found`, and `unsupported` success states; preserve typed failure envelopes.
  - _Requirements: 1–4, 9_

- [ ] 2. Make close consume resolved identities
  - Change TUI close to require `--workspace-id` and Desktop close to require resolved terminal address(es), without issuing discovery queries.
  - Carry the shared adapter into the vendored `kp-issue-finish` copy.
  - _Requirements: 5–6, 9_

- [ ] 3. Refactor closeout workflow and report contract
  - Update `skills/kp-issue-finish/SKILL.md` for lookup → conditional close → final lookup in terminal verification, cancellation cleanup, and merge cleanup.
  - Update the stable report template to expose cleanup lookup, optional close, and final lookup evidence distinctly.
  - _Requirements: 5–8_

- [ ] 4. Add behavior-focused contract tests
  - First add failing tests for each lookup state, no close after `not_found`, close after `found`, and report guidance.
  - Implement the minimum adapter and skill-document changes to pass the focused tests, then run the full test suite and Taskfile dry run.
  - _Requirements: 1–9_
