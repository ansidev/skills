## Summary
- **Feature**: `design-principles-decision-framework`
- **Discovery Scope**: Simple Addition
- **Key Findings**:
  - The target is a standalone Markdown skill; only `skills/design-principles/SKILL.md` needs to change.
  - The current text contains template placeholders and universal rules that conflict with the issue's requested evidence-based decision boundary.
  - No external technologies, libraries, or runtime integrations are involved.

## Research Log

### Existing skill and repository boundary
- **Context**: Determine the current implementation and the smallest file boundary for ASK-50.
- **Sources Consulted**: `skills/design-principles/SKILL.md`; ASK-50 description and acceptance criteria; repository instructions.
- **Findings**: The skill is self-contained. Its current purpose is to guide design, architecture, and tradeoff decisions. No `.kiro/steering/` directory or matching existing design-principles spec was found during discovery.
- **Implications**: Keep the implementation to the existing skill file and use repository/user instructions as contextual authority.

### External dependency and compatibility check
- **Context**: Check whether the approved approach depends on external components or introduces a compatibility blocker.
- **Sources Consulted**: Approved discovery direction and viability review.
- **Findings**: This is a documentation-only change. The viability review found no issues; external dependency, component compatibility, and licensing concerns do not apply.
- **Implications**: No new dependency or integration design is needed.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|---|---|---|---|---|
| Single-document guidance update | Rewrite the existing skill in place | Keeps one source of guidance and limits the change to the owning file | Wording must remain explicit enough to guide varied repositories | Selected; matches the approved scope |
| Patch individual current rules | Retain the existing structure and alter selected statements | Smaller textual edits | Leaves the template-driven structure and conflated decision model in place | Does not cover the requested change coherently |
| Remove the skill | Rely on repository-wide guidance | Eliminates stale guidance | Removes the existing cross-project decision aid | Out of scope and unnecessary |

## Design Decisions

### Decision: Keep the existing skill boundary and replace its decision model
- **Context**: ASK-50 requests usable decision guidance and all acceptance criteria target the existing skill.
- **Alternatives Considered**:
  1. Patch only individual rules.
  2. Remove the skill.
  3. Replace its placeholder-driven model with concise evidence-based guidance.
- **Selected Approach**: Rewrite the existing skill while preserving its purpose and entry point.
- **Rationale**: One document owns this guidance, and a cohesive rewrite removes conflicting rules in one reviewable change.
- **Trade-offs**: A concise general framework must identify authoritative project sources without assuming that every repository has the same rules.
- **Follow-up**: Verify all ASK-50 acceptance criteria against the final skill text.

### Decision: Use consequence, reversibility, and authorization for escalation
- **Context**: The current examples do not establish a reliable boundary between autonomous work and asking the user.
- **Alternatives Considered**:
  1. Use categorical lists as universal rules.
  2. Use material effect, reversibility, and existing authorization as the decision criteria.
- **Selected Approach**: Direct agents to act on routine, reversible choices within authorization and ask before consequential actions that are hard to reverse or outside authorization.
- **Rationale**: The criteria align with existing user and repository rules while avoiding fabricated project preferences.
- **Trade-offs**: Some decisions still require judgment; the skill must explain the criteria and label examples as illustrative.
- **Follow-up**: Check that no example reads as an exhaustive universal policy.

## Risks & Mitigations
- Broad repositories may document conflicting rules — direct agents to follow the stated priority and existing repository guidance rather than inventing a tie-breaker.
- Concision may obscure the escalation boundary — state material consequence, reversibility, and authorization directly and include illustrative examples only as needed.

## References
- ASK-50 issue description and acceptance criteria.
- `skills/design-principles/SKILL.md` (existing target document).
- Repository instructions in `AGENTS.md`.
