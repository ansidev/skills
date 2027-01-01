# Requirements Document

## Introduction
Issue implementers using the omp coding-agent runtime need the `kp-issue start` workflow to launch implementation through omp's goal mode. The current direct handoff uses the Pi `/goal` command, which is not an appropriate launch mechanism for an omp agent. This change must preserve the current launch behavior for other supported coding-agent runtimes.

## Boundary Context
- **In scope**: Choosing the implementation handoff for the current coding-agent runtime; passing a complete issue-specific goal to omp; preserving the handoff for other supported coding-agent runtimes; regression coverage for both behaviors.
- **Out of scope**: Changes to issue lookup, assignment, worktree lifecycle, status transitions, unrelated `kp-issue` commands, and the broader Kanpal issue lifecycle.
- **Adjacent expectations**: The launch must remain inside the existing issue worktree and respect the selected spec-backed or no-spec handoff. Host UI detection and coding-agent runtime identification are separate concerns.

## Requirements

### Requirement 1: Runtime-appropriate implementation handoff
**Objective:** As an issue implementer, I want `kp-issue start` to select a launch mechanism supported by the current coding agent, so that implementation can begin in the intended runtime.

#### Acceptance Criteria
1.1 When `kp-issue start` is running under the omp coding-agent runtime and its existing issue and worktree preconditions pass, the workflow shall launch implementation using omp goal mode and shall not invoke the Pi `/goal` command.
1.2 When `kp-issue start` is running under another supported coding-agent runtime, the workflow shall preserve that runtime's existing implementation launch behavior.
1.3 When the workflow cannot reliably identify the coding-agent runtime, it shall not select the omp launch path based only on host UI identity or the presence of an `omp` executable.
1.4 When a selected runtime's implementation launch fails, the workflow shall report the launch failure and shall not report that implementation started successfully.
1.5 When `kp-issue start` is invoked from a Pi session under the Tern host and not already inside the issue worktree, the workflow shall continue in that same session, enter the existing issue worktree, and use the selected spec-backed or no-spec handoff without launching a separate Pi agent.

### Requirement 2: Complete issue-specific goal
**Objective:** As an implementation agent, I want the omp goal to carry the issue's approved scope and work context, so that implementation starts with enough information to complete the requested work.

#### Acceptance Criteria
2.1 When the omp launch path starts implementation, the goal shall identify the issue key, the applicable approved specification or no-spec path, and the implementation scope needed to complete the issue.
2.2 When the omp launch path starts implementation, the goal shall direct the implementation agent to work in the existing isolated issue worktree.
2.3 When the issue's handoff mode or approved implementation scope cannot be established, the workflow shall stop and report the missing information instead of launching an incomplete goal.

### Requirement 3: Launch contract regression coverage
**Objective:** As a maintainer, I want automated checks for runtime-specific launch behavior, so that future workflow changes preserve omp support and existing runtime behavior.

#### Acceptance Criteria
3.1 When the issue-skill contract checks run, they shall verify that the omp runtime selects omp goal mode and does not select the Pi `/goal` handoff.
3.2 When the issue-skill contract checks run, they shall verify that supported non-omp runtime launch behavior remains present.
3.3 When the issue-skill contract checks run, they shall verify that the omp goal contains the issue-specific handoff context and is subject to the existing isolated-worktree requirement.
