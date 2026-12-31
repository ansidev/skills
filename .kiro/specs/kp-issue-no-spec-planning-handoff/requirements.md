# Requirements Document

## Introduction
Agents planning issues through `kp-issue plan` need a clear completion path when discovery explicitly determines that no specification is needed. The workflow shall complete a direct implementation handoff for that result and preserve the existing specification-based path.

## Boundary Context
- **In scope**: Explicit no-spec-needed discovery result, direct implementation handoff, status and final report, and synchronized workflow assertions.
- **Out of scope**: Changing the implementation or argument contract of `kp-issue start`; changing how discovery chooses a path; automatically invoking implementation from planning.
- **Adjacent expectations**: A spec-backed issue must continue to pass the requirements, design, and tasks approvals before moving to `todo` and offering `/kp-issue start`.

## Requirements

### Requirement 1: Explicit no-spec discovery outcome
**Objective:** As an agent planning an issue, I want an explicit no-spec discovery result to be recognized, so that a simple issue can complete planning without a specification.

#### Acceptance Criteria
1. When discovery explicitly returns Path B and states that no specification is needed, the `kp-issue plan` workflow shall select the no-spec planning path.
2. When discovery returns Path A, C, D, or E, the `kp-issue plan` workflow shall continue to use the applicable existing spec-based planning behavior.
3. If discovery is missing, fails, or does not explicitly identify a no-spec-needed result, the `kp-issue plan` workflow shall stop without treating the result as Path B or advancing the issue status.
4. When the no-spec planning path is selected, the workflow shall report that no specification was created and include the discovery rationale in its planning result.

### Requirement 2: Direct implementation handoff
**Objective:** As an issue owner, I want a completed no-spec planning result to identify the direct implementation handoff, so that I know how to proceed without starting a spec-dependent workflow.

#### Acceptance Criteria
1. When the no-spec planning path completes and the issue remains in backlog, the workflow shall preserve or establish the issue assignment before moving the issue to `todo`.
2. When the no-spec planning path completes, the workflow shall report the issue in verified `todo` as a direct implementation handoff and identify `/kp-issue start <issue-key> --no-spec` as the supported next command.
3. When the no-spec planning path completes, the workflow shall not invoke `/kp-issue start` automatically.
4. If moving the issue to `todo` fails or the final status cannot be verified, the workflow shall report the actual issue status and shall not claim that the direct implementation handoff completed.

### Requirement 3: Preserve spec-backed planning
**Objective:** As an issue owner planning work that needs a specification, I want the existing approval flow preserved, so that specification-backed implementation remains gated by reviewed requirements, design, and tasks.

#### Acceptance Criteria
1. When discovery determines that a specification is needed, the `kp-issue plan` workflow shall require approved requirements, design, and tasks before moving the issue to `todo`.
2. When a spec-backed issue is verified in `todo`, the workflow shall retain the existing explicit prompt asking whether to proceed with `/kp-issue start <issue-key>`.
3. When the no-spec path is added, the relevant `kp-issue` workflow copies and assertions shall cover the `--no-spec` next-command handoff and the preserved spec-backed approval path.

### Requirement 4: Keep the skill inventory documentation current
**Objective:** As a contributor maintaining local agent skills, I want the dependency inventory to match the repository's skill directories and configured install states, so that its guidance and parity checks remain accurate.

#### Acceptance Criteria
1. When a local skill directory is added or removed, the dependency document shall list the same local skill inventory in its summary matrix and per-skill reference headings.
2. When the dependency document reports local skill counts or installation state, it shall match the repository inventory and `config.yaml`, distinguishing explicitly uninstalled skills from skills not listed in the local configuration.
