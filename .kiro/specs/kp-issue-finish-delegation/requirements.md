# Requirements Document

## Introduction
Agents completing issue closeout need `kp-issue finish` to handle required `wt-rebase` delegation without reporting a false blocker. The workflow must check whether loaded `wt-rebase` instructions can be followed through a supported path in the current session and continue when they can.

## Boundary Context
- **In scope**: Operator-visible behavior when finish delegates to `wt-rebase`; distinguishing an absent invocation tool from a genuine inability to execute the procedure; accurate blocker reporting.
- **Out of scope**: Changing `wt-rebase` behavior, rebase semantics, issue lifecycle policy, or agent integrations.
- **Adjacent expectations**: The existing finish workflow's rebase, status, and closeout safety rules remain in force. `kp-issue-agent-portability` continues to own general invocation conventions.

## Requirements

### Requirement 1: Resolve nested-skill execution paths
**Objective:** As an operator completing an issue, I want the finish workflow to use executable `wt-rebase` instructions even when no separate skill-call tool is exposed, so that closeout does not stop on an untried invocation path.

#### Acceptance Criteria
1.1 When `kp-issue finish` delegates to `wt-rebase`, the workflow shall direct the agent to check the skill-loading and execution paths supported by the current session.
1.2 When `wt-rebase` is loaded and its procedure can be followed through a supported path, the agent shall follow that procedure instead of stopping solely because a distinct skill-call tool is absent.
1.3 If a distinct skill-call tool is absent, the workflow shall not treat that fact alone as proof that the rebase operation cannot be performed.
1.4 When the agent follows `wt-rebase`, it shall preserve the existing rebase safety constraints, including stopping on an unresolved conflict or failed required check.

### Requirement 2: Report confirmed blockers accurately
**Objective:** As an operator, I want a blocker report grounded in checked capabilities, so that I can distinguish real tool limitations from an invocation path the agent has not tried.

#### Acceptance Criteria
2.1 When no supported path can execute the loaded `wt-rebase` procedure, the agent shall state the specific unavailable capability and distinguish it from an untried invocation path.
2.2 When a required rebase operation is genuinely blocked, the finish workflow shall leave the issue status unchanged and report the relevant worktree state required by its safety rules.
2.3 When independent steps remain safe and authorized under the finish workflow, the agent shall continue those steps where the workflow permits and identify any that remain incomplete.
