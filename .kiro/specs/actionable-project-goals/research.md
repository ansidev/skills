## Summary
- **Feature**: actionable-project-goals
- **Discovery Scope**: Extension
- **Key Findings**:
  - `skills/project-goals/SKILL.md` currently uses unresolved project placeholders and universal example metrics, commands, and flows.
  - The skill mandates a fixed 70% verification allocation and requires raw proof for every completion claim, regardless of task scope or risk.
  - `skills/empirical-research/SKILL.md` reads `/project-goals`; keeping the skill name and purpose stable preserves this consumer.

## Research Log

### Existing skill and consumer boundary
- **Context**: Requirements change an existing skill that is referenced by another local skill.
- **Sources Consulted**: `skills/project-goals/SKILL.md`; `skills/empirical-research/SKILL.md`; ASK-49 description and acceptance criteria.
- **Findings**: The project-goals skill owns reusable guidance. The empirical-research skill references the guidance but does not own its definitions. No existing Kiro spec or steering file covers project-goals.
- **Implications**: Modify the existing skill in place and preserve its name. Keep the empirical-research workflow out of scope unless the revised guidance breaks its existing reference.

### Repository evidence and validation scope
- **Context**: Determine whether external dependencies or project-specific measurement configuration are needed.
- **Sources Consulted**: Direct source inspection and repository text search; the available codegraph service reported no index for this worktree.
- **Findings**: This changes a Markdown skill that agents load as executable instructions. No software dependency, API, data model, or configured project-goal catalog is required by the issue.
- **Implications**: Treat the skill file as the behavior implementation artifact, not general explanatory documentation. Use no new dependency. Validate the instructions against configured and unconfigured project cases and check local reference compatibility; do not invent measurements or commands.

### Task implementation classification
- **Context**: The task-generation rules exclude general documentation tasks, while this issue's required implementation artifact is a Markdown skill.
- **Sources Consulted**: `skills/project-goals/SKILL.md`; the task-generation review rules.
- **Findings**: The skill is loaded as agent instructions and directly governs goal selection and verification decisions.
- **Implications**: The implementation task changes executable agent behavior through the skill contract; it is not a general documentation-only task.

### Inventory parity and declared dependencies
- **Context**: The canonical test suite rejected the original one-file task because dependency inventory assertions describe an older skill set; the user approved expanding the issue to address this exact blocker.
- **Sources Consulted**: `tests/test_issue_skills.py` inventory-parity tests and helpers; `docs/skill-dependencies.md`; local `config.yaml` block; `skills/design-principles/SKILL.md`, `skills/empirical-research/SKILL.md`, and `skills/project-goals/SKILL.md`.
- **Findings**: The test helper derives sorted directory names from `skills/` excluding `lib/`, but one assertion and multiple document statements still expect 11. The current inventory has 14 directories. `design-principles` and `project-goals` name no external prerequisites; `empirical-research` references both as required sibling skills. The local config block has seven entries marked installed and four marked uninstalled; the three new directory names are not listed there.
- **Implications**: Update the document's matrix, per-skill reference, counts, known-gap inventory state, and verification stamp; update only the stale 11-count parity expectations while preserving the `wt-github-pr` contract assertions. Keep `config.yaml` and the three skill bodies unchanged.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Extend the existing skill | Keep project-goals as the single guidance source and revise its sections | Preserves current discovery path and local consumer reference | Requires clear separation between project-level metrics and task-level checks | Selected; smallest change that meets the issue |
| Add a separate verification skill | Move task-level checks into another skill | Could isolate distinct concerns | Splits closely related guidance and adds a new consumer-selection burden | Rejected as unnecessary for this scope |

## Design Decisions

### Decision: Keep one project-goals guidance source
- **Context**: The requirements distinguish ongoing project measurement from verification of a specific task.
- **Alternatives Considered**:
  1. Revise the current project-goals skill to explain both concepts and their relationship.
  2. Create a second skill for task-level verification.
- **Selected Approach**: Revise `skills/project-goals/SKILL.md` and keep its identity and local reference stable.
- **Rationale**: The existing skill is the project's entry point for outcome and verification guidance; a second skill is not needed to state their boundary.
- **Trade-offs**: The one document must keep the two concepts visibly distinct.
- **Follow-up**: Confirm the empirical-research reference remains valid after editing.

### Decision: Do not define a fallback metric
- **Context**: Projects or subsystems may have no documented scorecard or eval.
- **Alternatives Considered**:
  1. Supply a universal default target or command.
  2. State that the measurement is unavailable and choose task evidence based on change and risk.
- **Selected Approach**: Use the second option.
- **Rationale**: A universal default would contradict the source-of-truth requirement and risk fabricating project facts.
- **Trade-offs**: Project-level progress may remain unquantified until a project documents a metric.
- **Follow-up**: Ensure the missing-measurement guidance still requires appropriate task verification.

## Risks & Mitigations
- Readers may confuse scorecard outcomes with task checks — label the two concepts and state that tasks need not pass every scorecard.
- Examples may be mistaken for repository policy — label examples illustrative unless verified against the current repository.
- Removing fixed quotas may be read as permission to skip verification — require evidence appropriate to the behavior changed and its risk.