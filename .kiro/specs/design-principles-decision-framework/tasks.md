# Implementation Tasks

- [ ] 1. Replace placeholder decision guidance and align its dependency documentation
- [x] 1.1 Update the skill while preserving its existing entry point, purpose, frontmatter, and trigger
  - Direct agents to follow applicable documented user, repository, and project guidance and not invent undocumented principles; identify examples as illustrative.
  - Ground abstraction and dependency decisions in concrete problems, demonstrated maintenance costs, and existing conventions; remove universal call-site thresholds.
  - Explain autonomous action for reversible authorized choices and stop-and-ask for materially consequential or unauthorized decisions; qualify examples by material effect and reversibility.
  - Remove mandatory per-edit decision logging and calendar-based calibration unless documented project guidance establishes a clear need.
  - Observable completion: the skill retains its existing entry point, purpose, frontmatter, and trigger, with the placeholder-driven guidance replaced by the approved framework.
  - _Boundary: Design principles skill_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 4.1_

- [ ] 1.2 Synchronize the dependency reference and regression assertions
  - First align the regression assertions with the current skill role, no-external-prerequisite declaration, full base commit `e87cbe38605e8bebd03e4a45b413301940d1e35d`, and date `2026-12-30`.
  - Run the focused dependency-documentation tests against the unchanged reference and capture the expected failing assertions.
  - Update the design-principles and empirical-research reference sections to describe the current guidance and relationship.
  - Observable completion: the dependency reference and both regression assertions agree, and the focused checks pass.
  - _Boundary: design-principles and empirical-research dependency-reference sections and their regression assertions_
  - _Depends: 1.1_
  - _Requirements: 5.1, 5.2, 5.3, 6.1, 6.2_

- [ ] 1.3 Validate the completed decision guidance and dependency reference
  - Review the skill and both dependency-reference sections against every acceptance criterion.
  - Confirm no unresolved placeholders, universal call-site threshold, outdated priority-ladder/invariants claim, or unsupported mandatory process ritual remains.
  - Run the repository unittest suite and confirm the inventory, dependency, and stamp checks pass.
  - Observable completion: all requirement criteria are covered, the two reported regressions pass, and the full suite is green.
  - _Boundary: design principles skill, dependency reference, regression checks_
  - _Depends: 1.1, 1.2_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 4.1, 5.1, 5.2, 5.3, 6.1, 6.2_
