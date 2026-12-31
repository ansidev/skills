# Requirements Document

## Introduction
Issue implementers need a clear way to start directly implementable work that does not need a Kiro specification. The start workflow shall keep its approved-spec behavior as the default and offer a separate, explicit direct path with reliable implementation and completion evidence.

## Boundary Context
- **In scope**: Start argument handling, mode selection, preservation of the existing spec-backed handoff, direct `/goal` instructions, dependency guidance, and completion reporting.
- **Out of scope**: Changes to issue lifecycle gates, implementation or maintenance of `/goal` providers, and installation of external skills or extensions.
- **Adjacent expectations**: Both modes retain the existing issue lookup, assignment, worktree, and runtime preconditions. The direct mode depends on an available `/goal` provider. Superpowers skills are used where available; their automatic loading is not assumed.

## Requirements

### Requirement 1: Start mode argument handling
**Objective:** As an issue implementer, I want to select direct mode explicitly, so that I can choose the correct implementation handoff without changing the default behavior.

#### Acceptance Criteria
1.1 When the start workflow receives exactly one issue key and the optional `--no-spec` flag in either order, the workflow shall identify the issue key and select the requested mode.
1.2 When the start workflow receives an issue key without `--no-spec`, the workflow shall select the spec-backed mode.
1.3 If the issue key is missing, the start workflow shall preserve its existing request for the user to supply an issue key.

### Requirement 2: Default spec-backed behavior
**Objective:** As an issue implementer, I want the existing specification approval gate to remain in force by default, so that implementation follows approved requirements, design, and tasks.

#### Acceptance Criteria
2.1 When the start workflow is invoked without `--no-spec`, the workflow shall require an unambiguous Kiro specification whose requirements, design, and tasks approval states are all approved before invoking `/kiro-impl`.
2.2 If the required specification is missing, ambiguous, or has an unapproved phase, the workflow shall stop and report the specific blocker without invoking `/kiro-impl`.
2.3 When the default spec-backed mode proceeds, the workflow shall retain the existing issue lookup, assignment, worktree, runtime, implementation, validation, commit, and completion-status gates.

### Requirement 3: Direct implementation handoff
**Objective:** As an issue implementer, I want direct mode to provide a disciplined implementation handoff, so that a change can proceed without a Kiro specification while retaining TDD and verification.

#### Acceptance Criteria
3.1 When the start workflow is invoked with `--no-spec` and its existing issue, assignment, worktree, and runtime preconditions pass, the workflow shall not require a Kiro specification or its approval metadata.
3.2 When direct mode proceeds, the workflow shall first invoke `/goal` with instructions to implement using test-driven development, verify the implementation, and record measurable evidence that users can review and evaluate.
3.3 When the `/goal` provider is unavailable, the workflow shall stop before implementation and report that a compatible provider is required.
3.4 When direct-mode implementation completes, the workflow shall retain the existing validation, local commit, and `in-review` status transition requirements.
3.5 When direct mode completes, the workflow shall report the implementation outcome and point to the recorded evidence and verification results.

### Requirement 4: Dependency guidance
**Objective:** As an agent configuring the start workflow, I want provider and skill dependencies stated accurately, so that the direct path is usable in supported environments.

#### Acceptance Criteria
4.1 When the start workflow documents TDD and verification dependencies, it shall name obra/superpowers `test-driven-development` and `verification-before-completion` and state that agents use them where available.
4.2 When the start workflow documents `/goal` provider guidance, it shall identify `tmonk/pi-goal-x` for Pi and oh-my-pi, and require another coding agent to have a compatible extension or plugin that provides `/goal`.
4.3 When the start workflow describes direct-mode instructions, it shall not imply that `/goal` automatically loads the named Superpowers skills or that `tmonk/pi-goal-x` supports agents beyond Pi and oh-my-pi.

### Requirement 5: Completion evidence
**Objective:** As a reviewer, I want measurable implementation and verification evidence in the completion report, so that I can evaluate the direct-mode result.

#### Acceptance Criteria
5.1 When direct-mode implementation completes, the completion report shall include the verification performed and its observed result.
5.2 When measurable evidence is recorded, the completion report shall identify the evidence and include a value or result that a reviewer can evaluate.
5.3 If implementation or verification does not complete successfully, the workflow shall report the failure and shall not describe the work as successfully verified.
