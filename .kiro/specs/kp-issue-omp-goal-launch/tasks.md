# Implementation Plan

- [x] 1. Validate the authenticated Kanpal runtime identity
  - Reuse the existing issue lookup, exact linked-worktree lookup, and worktree gate; they already exist in `start` and do not require setup changes for ASK-63.
  - Always call `kanpal_get_me` after issue/worktree lookup and before assignment, status mutation, or host agent startup; reuse its agent ID if self-assignment is needed.
  - Verify built-in runtime types against `kanpal_list_agent_runtimes`; require custom runtimes to have non-empty names and configured commands.
  - Stop before assignment, status mutation, or launch when identity lookup fails, runtime configuration is malformed, built-in type is unregistered, or registry verification fails.
  - Observable completion: valid runtime records reach routing; invalid or unverifiable records stop before issue mutation or agent launch.
  - _Boundary: Start Runtime Branch_
  - _Requirements: 1.3_

- [x] 2. Route OMP and known non-OMP runtimes
  - Select OMP only for `runtime.type == "custom"`, exact `runtime.name == "OMP"`, and a configured command; skip managed-host Pi startup for OMP.
  - Preserve existing handoff behavior for registry-listed built-ins and complete non-OMP custom runtimes. Do not infer OMP from host UI identity or executable presence.
  - Observable completion: verified OMP, built-in, and other custom runtime identities reach the intended OMP or existing handoff branch before host Pi bootstrap.
  - _Boundary: Start Runtime Branch_
  - _Depends: 1_
  - _Requirements: 1.1, 1.2_

- [x] 3. (P) Build the complete issue-specific OMP goal
  - For spec-backed mode, name the approved spec and ordered tasks; for no-spec mode, include issue description and acceptance criteria.
  - Include issue key, implementation scope, and exact linked-worktree constraint. Require TDD, selected task-specific skill validation, command/result evidence in completion reporting, and honest reporting of failed or unrun checks.
  - Stop and report missing mode or approved scope before launch.
  - Observable completion: both modes construct complete goals with implementation and verification expectations; missing inputs stop goal construction.
  - _Boundary: OMP Goal Builder and Launch_
  - _Depends: 1, 2_
  - _Requirements: 2.1, 2.2, 2.3_

- [x] 4. (P) Test runtime identity and handoff routing
  - Assert exact custom OMP identity selects the OMP branch, skips managed Pi startup, and does not use Pi `/goal`; registered built-ins and complete non-OMP custom runtimes preserve current routes.
  - Assert missing/unavailable identity, malformed custom config, unregistered built-ins, or registry failure stop before mutation/launch. Assert host UI identity and executable presence alone cannot select OMP.
  - Observable completion: contract checks cover identity validation, OMP selection, failure-before-mutation, and supported non-OMP spec/direct/managed routes.
  - _Boundary: Issue Skill Contract Tests_
  - _Depends: 1, 2_
  - _Requirements: 1.1, 1.2, 1.3, 3.1, 3.2_

- [x] 5. (P) Launch the validated OMP goal and report failures
  - Run the configured OMP command with `--auto-approve --goal` from the verified issue worktree after the existing worktree gate.
  - If the command is unavailable or launch fails, report the failure, make no success claim, and leave the issue `in-progress` under the existing pre-launch transition without rollback.
  - Observable completion: valid goals launch from the issue worktree; unavailable command and process failure are reported accurately with existing issue status retained.
  - _Boundary: OMP Goal Builder and Launch_
  - _Depends: 1, 2, 3_
  - _Requirements: 1.1, 1.4, 2.2_

- [x] 6. Test OMP goal and launch-failure contracts
  - Assert both mode-specific goal contexts, issue key, implementation scope, worktree requirement, TDD, selected task-specific validation, command/result evidence, and honest reporting of failed or unrun checks.
  - Assert missing mode/scope, unavailable OMP command, and launch failure are reported; failure makes no success claim and does not roll back the `in-progress` issue status.
  - Observable completion: tests cover complete goal context, verification expectations, refusal of incomplete goals, command availability, and failure-state behavior.
  - _Boundary: Issue Skill Contract Tests_
  - _Depends: 4, 5_
  - _Requirements: 1.4, 2.1, 2.2, 2.3, 3.3_

- [x] 7. Implement and verify Tern inline Pi handoff
  - In a Pi session hosted by Tern and running outside the issue worktree, verify the authenticated `pi` runtime and exact `ASK-63` worktree lookup; continue in the same Pi session through the worktree gate without invoking the unsupported Tern `agent-start` operation.
  - Preserve the selected handoff after entering the issue worktree: approved spec-backed mode uses `kiro-impl`; direct mode uses `/goal`.
  - Keep the OMP smoke check: verify the authenticated custom OMP runtime and configured `omp --auto-approve --goal` command starts from the ASK-63 worktree without managed Pi bootstrap.
  - Observable completion: both runtime sessions report identity, host route, exact issue worktree, selected handoff, and observed result; the Pi/Tern route creates no second agent.
  - _Boundary: Integration of Start Runtime Branch and OMP Goal Builder and Launch_
  - _Depends: 1, 2, 3, 4, 5, 6_
  - _Requirements: 1.1, 1.2, 1.5, 2.2_
