# Requirements Document

## Introduction
Agents planning issues through `kp-issue plan` need a clear completion path when discovery explicitly determines that no specification is needed. After reporting the no-spec outcome, the workflow shall offer the issue owner an explicit choice to start implementation through the supported no-spec start command.

## Boundary Context
- **In scope**: Explicit no-spec-needed discovery result, direct implementation handoff, the opt-in start prompt, status and final report, and synchronized workflow assertions.
- **Out of scope**: Changing the implementation or argument contract of `kp-issue start`; automatically invoking implementation without an explicit affirmative choice; changing how discovery chooses a path.
- **Adjacent expectations**: A spec-backed issue must continue to pass the requirements, design, and tasks approvals before moving to `todo` and offering the existing spec-backed start prompt.

## Requirements

### Requirement 1: Explicit no-spec discovery outcome
**Objective:** As an agent planning an issue, I want an explicit no-spec discovery result to be recognized, so that a simple issue can complete planning without a specification.

#### Acceptance Criteria
1. When discovery explicitly returns Path B and states that no specification is needed, the `kp-issue plan` workflow shall select the no-spec planning path.
2. When discovery returns Path A, C, D, or E, the `kp-issue plan` workflow shall retain the applicable existing spec-based planning behavior for that path: generate or update the required specification(s), require approved requirements, design, and tasks before moving the issue to `todo`, and preserve the existing spec-backed prompt to proceed with `/kp-issue start <issue-key>` after `todo` is verified. Path A shall update its existing specification without creating a duplicate; Paths C, D, and E shall follow their applicable discovery-defined specification generation and approval flow.
3. If discovery is missing, fails, or does not explicitly identify a no-spec-needed result, the `kp-issue plan` workflow shall stop without treating the result as Path B or advancing the issue status.
4. When the no-spec planning path is selected, the workflow shall report that no specification was created and include the discovery rationale in its planning result.

### Requirement 2: Opt-in direct implementation handoff
**Objective:** As an issue owner, I want to choose whether to start implementation after a completed no-spec plan, so that implementation begins only when I explicitly request it.

#### Acceptance Criteria
1. When the no-spec planning path completes and the issue is still in `backlog`, the workflow shall preserve or establish the issue assignment before moving the issue to `todo`.
2. When the no-spec planning path completes, the workflow shall verify that the issue is in `todo` before presenting the implementation choice.
3. When the no-spec outcome is reported for issue `<issue-key>`, the workflow shall ask whether to run `/kp-issue start <issue-key> --no-spec`.
4. When the user explicitly selects Yes, the workflow shall invoke `/kp-issue start <issue-key> --no-spec`.
5. When the user selects No, provides no answer, cancels, or gives an unrecognized answer, the workflow shall not invoke `kp-issue start` and shall leave implementation available for a later manual start.
6. If moving the issue to `todo` fails or the final status cannot be verified, the workflow shall report the actual issue status and shall not claim that the direct implementation handoff completed or ask to start implementation.

### Requirement 3: Preserve spec-backed planning
**Objective:** As an issue owner planning work that needs a specification, I want the existing approval flow preserved, so that specification-backed implementation remains gated by reviewed requirements, design, and tasks.

#### Acceptance Criteria
1. When discovery determines that a specification is needed, the `kp-issue plan` workflow shall require approved requirements, design, and tasks before moving the issue to `todo`.
2. When a spec-backed issue is verified in `todo`, the workflow shall retain the existing explicit prompt asking whether to proceed with `/kp-issue start <issue-key>`.
3. When the no-spec start prompt is added, the repository-maintained `kp-issue` workflow and its contract assertions shall cover the `--no-spec` opt-in handoff and the preserved spec-backed approval path; any repository-owned workflow mirrors shall be synchronized.

### Requirement 4: Keep the skill inventory documentation current
**Objective:** As a contributor maintaining local agent skills, I want the dependency inventory to match the repository's skill directories and configured install states, so that its guidance and parity checks remain accurate.

#### Acceptance Criteria
1. When a local skill directory is added or removed, the dependency document shall list the same local skill inventory in its summary matrix and per-skill reference headings.
2. When the dependency document reports local skill counts or installation state, it shall match the repository inventory and `config.yaml`, distinguishing explicitly uninstalled skills from skills not listed in the local configuration.
