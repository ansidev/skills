# Requirements Document

## Introduction

Agents consulting the design-principles skill need a dependable way to make design and tradeoff decisions using the actual project context. The skill shall provide concise guidance that follows documented project and repository rules, evaluates choices from evidence, and escalates decisions according to consequence and authorization.

## Boundary Context

- **In scope**: Decision guidance in `skills/design-principles/SKILL.md`, its `design-principles` and `empirical-research` entries in `docs/skill-dependencies.md`, and regression assertions for those entries and the document verification stamp in `tests/test_issue_skills.py`.
- **Out of scope**: Defining project-wide invariants, changing repository authorization rules, changing unrelated dependency entries or tests, or adding enforcement tooling.
- **Adjacent expectations**: Existing user instructions and repository rules remain authoritative; the skill and its dependency reference must not override them.

## Requirements

### Requirement 1: Use documented project guidance
**Objective:** As an agent, I want project-specific guidance to come from available authoritative sources, so that I do not invent preferences or invariants.

#### Acceptance Criteria
1. When user instructions, repository instructions, or documented project principles apply to a decision, the design-principles skill shall direct the agent to follow those instructions according to their stated priority.
2. If no project-specific principle is documented for a decision, the design-principles skill shall direct the agent not to fabricate one.
3. If the design-principles skill includes examples, the skill shall identify them as examples and shall not present them as facts about every project.

### Requirement 2: Evaluate abstractions and dependencies from evidence
**Objective:** As an agent, I want tradeoffs evaluated against the actual codebase and maintenance costs, so that design choices fit demonstrated project needs.

#### Acceptance Criteria
1. When considering an abstraction or dependency, the design-principles skill shall direct the agent to consider the concrete problem it addresses, demonstrated maintenance costs, and relevant existing conventions.
2. The design-principles skill shall not require a universal number of call sites or another arbitrary threshold as a condition for an abstraction or dependency.

### Requirement 3: Match autonomy to consequence and authorization
**Objective:** As an agent, I want clear guidance about when to act and when to ask, so that routine work proceeds autonomously while consequential decisions receive user input when needed.

#### Acceptance Criteria
1. When a decision is reversible, within the user's request, and permitted by applicable repository instructions, the design-principles skill shall direct the agent to make the decision and proceed without unnecessary user questions.
2. When a decision has material consequences that are difficult to reverse, or falls outside the user's or repository's authorization, the design-principles skill shall direct the agent to stop the dependent action and ask the user for a decision.
3. When describing consequential decisions, the design-principles skill shall distinguish their material effect and reversibility from routine implementation choices; examples shall be illustrative rather than exhaustive project rules.

### Requirement 4: Avoid unsupported process rituals
**Objective:** As an agent, I want process requirements to have a documented purpose, so that decision guidance remains useful and proportionate.

#### Acceptance Criteria
1. The design-principles skill shall not require per-edit decision logging or calendar-based calibration unless applicable project guidance establishes a clear need for that practice.

### Requirement 5: Keep dependency documentation accurate
**Objective:** As a maintainer, I want the dependency reference to describe the current design-principles guidance, so that agents are not directed to rules the skill no longer contains.

#### Acceptance Criteria
1. When the design-principles skill's purpose or guidance changes, the dependency reference shall describe its current role without retaining superseded claims about a universal priority ladder or project invariants.
2. When the dependency reference describes prerequisites for the design-principles skill, it shall state that there are no declared external prerequisites.
3. When the dependency reference describes how empirical-research uses design-principles, it shall reflect the current documented-guidance and evidence-based decision framework.

### Requirement 6: Keep dependency regression checks aligned
**Objective:** As a maintainer, I want regression assertions to match the dependency reference, so that the repository suite catches real documentation drift.

#### Acceptance Criteria
1. When dependency documentation is checked, the regression suite shall verify the current design-principles role and its no-external-prerequisite declaration while preserving skill inventory and dependency parity checks.
2. When the dependency document records base commit `e87cbe38605e8bebd03e4a45b413301940d1e35d` and date `2026-12-30`, the regression assertion shall check those exact full commit and date values.
