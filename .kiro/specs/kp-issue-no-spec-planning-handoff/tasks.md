# Implementation Plan

- [x] 1. Add ASK-61-supported direct handoff to issue planning
- [x] 1.1 Update the planning workflow for Path B
  - Before the workflow advertises `/kp-issue start <issue-key> --no-spec`, verify that the implementation baseline contains ASK-61's mode; if it is absent, stop and leave this change incomplete until the dependency is available, without changing start behavior in ASK-54 scope.
  - With the dependency present, only explicit Path B reports that no spec was created and includes the discovery rationale; preserve or establish assignment before moving the issue to `todo`, then verify the final status.
  - Name `/kp-issue start <issue-key> --no-spec` as the next command without invoking it. Preserve the spec-backed approval gates and existing `/kp-issue start <issue-key>` question.
  - On assignment, transition, or verification failure, report actual issue status and make no completion claim.
  - Observable completion: the Path B report is produced only with the supported dependency and verified `todo`; each failure outcome reports actual status without a completion claim.
  - _Boundary: Plan Workflow_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2_
- [x] 1.2 (P) Add regression assertions for both planning routes and failure outcomes
  - Assert explicit Path B reports the supported command and does not invoke start.
  - Assert missing, failed, or ambiguous discovery does not select Path B or advance status.
  - Assert assignment failure, transition failure, and unverifiable final status report the actual status without claiming handoff completion.
  - Assert spec-backed planning retains the requirements/design/tasks approval gates and existing start question.
  - Author tests solely against the approved contract without editing workflow files; the assertions can be prepared independently of task 1.1.
  - Observable completion: assertions distinguish both planning routes and all named failure outcomes.
  - _Boundary: Workflow Assertions_
  - _Requirements: 1.1, 1.3, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3_

- [x] 2. Synchronize and verify the installed planning workflow copy
- [x] 2.1 Copy the canonical workflow to the installed copy and verify the Pi-visible path resolves to identical content after task 1 completes.
  - Observable completion: installed and canonical workflows contain identical Path B command and spec-backed behavior.
  - _Depends: 1.1, 1.2_
  - _Requirements: 3.3_

- [x] 3. Repair local skill inventory parity validation
- [x] 3.1 Keep dependency rows, headings, counts, and configured-state assertions aligned with local skill directories and `config.yaml`.
  - Observable completion: the existing parity assertions pass and the dependency document remains accurate for the repository inventory.
  - _Requirements: 4.1, 4.2_
