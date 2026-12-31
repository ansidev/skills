## Summary
- **Feature**: `empirical-research-scope`
- **Discovery Scope**: Extension
- **Key Findings**:
  - `skills/empirical-research/SKILL.md` is a single standalone guidance file with unconditional source, experiment, and memo requirements.
  - The issue’s acceptance criteria can be implemented in that file without adding a technical dependency.
  - The `.kiro/steering/` directory is empty; no project steering constraints were available.

## Research Log

### Existing skill and scope
- **Context**: Determine whether the requested behavior fits an existing skill boundary and whether another spec overlaps.
- **Sources Consulted**: `skills/empirical-research/SKILL.md`; ASK-51 title, description, and acceptance criteria; `.kiro/specs/*/spec.json` metadata.
- **Findings**: The current skill mandates reading standing skills, a quantified hypothesis, live primary sources, an experiment on real repository data, and a six-line memo for every new ask. No existing spec metadata covers this skill’s scope-aware research workflow.
- **Implications**: Keep the change within the existing skill. Make research and memo output conditional on decision relevance; never treat absent data as an experiment prerequisite to fabricate.

### Technical dependencies
- **Context**: Check whether design discovery needs external technical research.
- **Sources Consulted**: Existing skill file and repository top-level structure.
- **Findings**: This is a Markdown guidance change with no new library, API, runtime, or external integration.
- **Implications**: No external technology research or dependency verification is needed.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| One scope-aware skill | Revise the existing skill’s workflow in place | One entry point; directly maps to the acceptance criteria | Wording must prevent research from becoming universal again | Selected |
| Separate evidence and experiment skills | Split workflow across multiple skill boundaries | Independent ownership | Adds navigation and overlapping applicability rules to a small guidance change | Rejected as unnecessary |

## Design Decisions

### Decision: Keep one conditional workflow in the existing skill
- **Context**: The issue changes when the current skill should apply and how its existing research steps are performed.
- **Alternatives Considered**:
  1. Revise one skill in place.
  2. Split evidence gathering and experimentation into separate skills.
- **Selected Approach**: Keep applicability, evidence, experiment feasibility, and summary guidance in `skills/empirical-research/SKILL.md`.
- **Rationale**: The four behaviors form one user decision flow and one existing skill boundary.
- **Trade-offs**: One document must keep the decision flow easy to scan; splitting would add handoffs and duplicated scope rules.
- **Follow-up**: Ensure examples show both when research applies and when routine work can proceed directly.

### Decision: Keep standing guidance changes out of scope
- **Context**: The current skill reads `design-principles` and `project-goals` and asks users to propose updates.
- **Selected Approach**: Consult adjacent guidance only when relevant; do not require universal reads or edits as part of this workflow.
- **Rationale**: The issue targets the cost of universal research obligations; adjacent document changes are not needed to meet its acceptance criteria.
- **Trade-offs**: A genuinely discovered conflict may require a separately scoped follow-up.

## Risks & Mitigations
- Broad triggers could make research mandatory for routine work — require a plausible material effect on a decision and include skip examples.
- Evidence labels could turn every answer into a report — require them for research-backed claims, not ordinary unsupported-by-research responses.
- Experiment conditions could encourage invented measurements — stop when suitable real data or a feasible check is absent.

## References
- `skills/empirical-research/SKILL.md` — current workflow under revision.
- ASK-51 issue record — requested change and acceptance criteria.
