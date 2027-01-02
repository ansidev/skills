# Implementation Plan

- [ ] 1. Update finish delegation instructions
  - Direct the agent to check the skill-loading and execution paths supported by the current session.
  - State that loaded, executable `wt-rebase` instructions are followed through an available supported path even when a distinct skill-call tool is absent.
  - Keep the loaded procedure authoritative, and preserve existing rebase failure, issue-status, worktree-reporting, and permitted continuation rules.
  - Observable completion: the Rebase step separately describes the executable-loaded-instructions path and a genuinely unavailable operation path, without authorizing a bypass.
  - _Boundary: Finish Rebase delegation contract_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3_

- [ ] 2. Add focused contract coverage for finish delegation
  - Assert that absence of a distinct skill-call tool alone does not cause a stop when loaded instructions are executable.
  - Assert that genuine unavailability is reported specifically and that existing status, worktree, and safe-continuation rules remain represented.
  - Preserve existing supported invocation and safety coverage.
  - Observable completion: contract checks distinguish the executable loaded-instructions case from a genuine blocker against the updated finish workflow.
  - _Boundary: Finish workflow contract checks_
  - _Depends: 1_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3_
