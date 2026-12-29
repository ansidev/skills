# Requirements Document

## Introduction
Repository contributors and agents use `skills/project-goals/SKILL.md` to guide project planning and completion. The skill shall help them apply documented project goals and scorecards without inventing missing facts, and select task verification that is concrete and proportional to the change and its risk. Maintainers use `docs/skill-dependencies.md` and `tests/test_issue_skills.py` to keep the documented local-skill inventory consistent with the repository.

## Boundary Context
- **In scope**: Guidance for documented project goals, project-level scorecards, absent metrics or evals, task-level verification, and illustrative examples; the local-skill dependency inventory and its parity assertions.
- **Out of scope**: Choosing or configuring project-specific goals, metrics, pass bars, eval commands, user flows, or autonomy thresholds; changing skill installation behavior in `config.yaml` or the content of unrelated skills.
- **Adjacent expectations**: The existing `skills/empirical-research/SKILL.md` consumes project-goals and design-principles guidance; preserve those references while documenting dependencies.

## Requirements

### Requirement 1: Use documented project context
**Objective:** As a repository contributor or agent, I want project-goals guidance to reflect repository evidence, so that I can apply it without inventing project facts.

#### Acceptance Criteria
1. When project goals, scorecards, targets, commands, user flows, or autonomy policies are documented in relevant project context, the project-goals skill shall direct the reader to use those documented values and identify their source.
2. If a relevant value is not documented, the project-goals skill shall direct the reader not to invent it or present an illustrative value as a project fact.
3. The project-goals skill shall contain no unresolved template placeholders.

### Requirement 2: Separate scorecards from task verification
**Objective:** As a contributor or agent, I want project-level measurement kept distinct from task-level checks, so that each is used for its intended purpose.

#### Acceptance Criteria
1. The project-goals skill shall describe project-level scorecards as measures of ongoing project or subsystem outcomes.
2. When a task is planned or completed, the project-goals skill shall describe task-level verification as evidence that the change meets its expected behavior and does not introduce relevant regressions.
3. The project-goals skill shall not require every task to define or pass every project-level scorecard.

### Requirement 3: Handle missing metrics and evals
**Objective:** As a contributor or agent working without configured measurements, I want the guidance to remain actionable, so that absent metrics do not cause invented targets or skipped verification.

#### Acceptance Criteria
1. If a project or subsystem has no documented relevant metric or eval, the project-goals skill shall direct the reader to state that the measurement is unavailable rather than fabricate a target, pass bar, or command.
2. If a relevant metric or eval is unavailable, the project-goals skill shall direct the reader to verify the task through other available evidence appropriate to the change, such as a focused check of expected behavior or an observable manual review.
3. Where an example includes a metric, target, command, user flow, or autonomy threshold, the project-goals skill shall label it as illustrative unless it is verified against the current repository.

### Requirement 4: Scale verification to change and risk
**Objective:** As a contributor or agent, I want verification guidance that reflects the change and its risk, so that evidence is useful without arbitrary effort quotas.

#### Acceptance Criteria
1. When a task changes behavior, the project-goals skill shall direct the reader to choose checks that exercise the changed behavior and relevant callers or failure paths.
2. When a task is limited in scope and risk, the project-goals skill shall permit focused verification that directly covers the change.
3. When a task has broader impact or higher risk, the project-goals skill shall direct the reader to add checks for affected integrations, regressions, or operational effects that are relevant to that risk.
4. The project-goals skill shall not prescribe a fixed percentage of effort for verification or an unsupported numeric pass bar as a universal requirement.

### Requirement 5: Keep local skill dependency inventory in parity
**Objective:** As a repository maintainer, I want the dependency document and its tests to reflect the actual local skill directories, so that prerequisite guidance and inventory checks remain accurate.

#### Acceptance Criteria
1. The dependency document shall list every current skill directory under `skills/`, excluding the shared `lib/` directory, exactly once and in the repository's inventory order in both the summary matrix and per-skill reference.
2. The dependency document shall describe `design-principles` and `project-goals` as having no declared external prerequisites, and shall describe `empirical-research` as requiring its `design-principles` and `project-goals` sibling skills.
3. The dependency document shall state the current local skill count and the count of locally configured installed skills consistently with `skills/` and `config.yaml`, and distinguish directories not listed in the local config from entries explicitly marked uninstalled.
4. The dependency inventory tests shall verify the complete current 14-skill inventory, its order and counts, while preserving the `wt-github-pr` dependency assertions.
5. The dependency document's verification stamp shall identify the base commit and date used to verify the current inventory.
