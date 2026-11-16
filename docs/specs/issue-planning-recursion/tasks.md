# Tasks: issue-planning-recursion

- [ ] 1. Establish and implement runtime contracts
- [ ] 1.1 Prepare repository and host fixtures
  - Create Git fixtures covering matching and mismatching common directories, wrong branches, issue-key directory mismatch and canonical paths, plus host stubs.
  - Verify each fixture distinguishes the intended context.
  - _Boundary: Test infrastructure_
  - _Requirements: 1.1, 1.3, 5.1_

- [ ] 1.2 Implement planning context classification
  - Register and validate the new operation and return the documented context, path, reason and error envelopes.
  - Resolve the target repository correctly and classify TUI caller evidence and Desktop unknown identity.
  - Update the runtime contract documentation; verify current, external, unknown and mismatched repository responses.
  - _Boundary: Runtime context_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 4.2_

- [ ] 1.3 Add the planning launch reuse control
  - Add the explicit no-reuse option while preserving the existing default for other callers and retaining busy-pane fallback.
  - Update the option contract; verify planning can skip idle reuse and launch in a fallback pane.
  - _Boundary: Runtime launch_
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [ ] 1.4 Preserve host diagnostics
  - Capture underlying failures without losing shell exit status, using the canonical redaction and output bounds.
  - Update the diagnostic contract; verify host errors contain a sanitized underlying cause.
  - _Boundary: Runtime diagnostics_
  - _Requirements: 3.1, 3.2, 3.3_

- [ ] 2. Integrate planning behavior
- [ ] 2.1 Align bundled runtime adapters
  - Integrate applicable canonical contracts and diagnostics into each vendored copy while preserving skill-specific operations.
  - Update the bundled contract documentation; verify each relevant CLI exposes the intended behavior.
  - _Boundary: Adapter integration_
  - _Depends: 1.2, 1.3, 1.4_
  - _Requirements: 3.4, 5.3_

- [ ] 2.2 Route planning entry and launch
  - Select current, external or unknown before launch; ask for invocation-scoped confirmation when identity is unknown and stop on denial, cancellation or no answer.
  - Continue in a confirmed current session and launch externally with reuse disabled; a failed or unknown launch stops without advancing status.
  - Retain the existing approval gates. Planning does not reuse agents, so the reused-agent delivery requirements apply if reuse is later enabled under the documented exact-target, single-delivery contract.
  - _Boundary: Planning workflow_
  - _Depends: 2.1_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.4, 4.3_

- [ ] 2.3 Revalidate before specification work
  - Re-read the issue and verify backlog status and the linked worktree and exact branch before writing specifications.
  - Verify failed or unknown host operations stop without changing issue status; preserve existing approval gates.
  - _Boundary: Planning workflow_
  - _Requirements: 1.4, 4.1, 4.2, 4.3_

- [ ] 3. Verify integration
- [ ] 3.1 Test planning entry and re-entry
  - Exercise TUI and Desktop current, external and unknown contexts, recursive entry, incorrect workspace and repository, branch and path mismatches.
  - Verify confirmation, refusal, cancellation and no answer produce the expected routing, without launch or status change on refusal.
  - _Boundary: Planning tests_
  - _Depends: 2.2, 2.3_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 4.2, 5.1, 5.2_

- [ ] 3.2 Test launch failures and diagnostics
  - Exercise disabled reuse, busy-pane fallback and applicable shared and bundled CLIs, including redaction, output bounds and underlying failure details.
  - Verify failed or unknown launch outcomes do not advance Kanpal issue status; the tests pass against the shipped copies.
  - _Boundary: Runtime and planning integration tests_
  - _Depends: 2.1, 2.3_
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 4.1, 5.2, 5.3_

- [ ] 3.3 Verify the complete change
  - Run the full Python test suite and record actual available live TUI and Desktop checks.
  - Confirm the suite passes and identify any live scenarios that could not be verified.
  - _Boundary: Integration validation_
  - _Requirements: 5.1, 5.2, 5.3_
