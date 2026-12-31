# Implementation Plan

- [x] 1. Add the explicit no-spec-needed handoff to issue planning
  - Route only an explicit discovery Path B result that says no specification is needed into the direct handoff; preserve the existing spec-backed path and stop on absent, failed, or ambiguous discovery.
  - Preserve or establish assignment, transition the issue to `todo`, and verify the final status before reporting completion.
  - Report the rationale and direct implementation handoff; do not offer `/kp-issue start` for this path.
  - Preserve the requirements/design/tasks approval gates and start question for spec-backed issues.
  - Observable completion: Path B reports a verified `todo` direct handoff with no start prompt; failures report actual status without a completion claim.
- [x] 1. Add ASK-61-supported direct handoff to issue planning
- [x] 1.1 Update the planning workflow for Path B
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2_
- [x] 1.2 (P) Add regression assertions for both planning routes and failure outcomes

- [x] 2. Add regression assertions for the planning outcomes
  - Assert that explicit Path B completes without spec files or approval metadata and reports the direct handoff without the start prompt.
  - Assert that absent, failed, or ambiguous discovery does not select Path B or advance issue status.
  - Assert that spec-backed planning still requires approved requirements, design, and tasks and retains the `/kp-issue start` question.
  - Observable completion: regression assertions distinguish Path B, uncertain discovery, and the spec-backed route.
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3_

- [x] 3. Synchronize and verify the installed planning workflow copy
  - Copy the canonical repository workflow to the installed `.agents` workflow path.
  - Confirm the Pi-visible workflow path resolves to the same installed copy.
  - Observable completion: installed `.agents` and Pi-visible `plan.md` match the canonical repository workflow byte-for-byte.
- [x] 2. Synchronize and verify the installed planning workflow copy
- [x] 2.1 Copy the canonical workflow to the installed copy and verify the Pi-visible path resolves to identical content after task 1 completes.
  - _Requirements: 3.3_

- [x] 4. Repair local skill inventory parity validation
  - Update the dependency inventory document so its matrix rows and reference headings match all local skill directories.
  - Align count and installation-state descriptions with repository inventory and `config.yaml`, distinguishing explicitly uninstalled entries from unconfigured directories.
  - Keep `config.yaml` installation state unchanged.
  - Observable completion: the inventory parity/count assertions pass and the dependency document describes all 14 current local skill directories accurately.
  - _Requirements: 4.1, 4.2_
