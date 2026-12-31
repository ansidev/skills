# Design: Design Principles Decision Framework

## Overview

This change replaces the placeholder-driven guidance in `skills/design-principles/SKILL.md` with a concise decision framework for agents making design, architecture, and tradeoff decisions. It also updates the corresponding dependency reference and regression assertions so those descriptions remain aligned with the skill.

The implementation changes one skill, the two relevant sections of `docs/skill-dependencies.md`, and their regression checks. It adds no runtime behavior or dependencies.

### Goals
- Make documented user and repository guidance the source of project-specific principles.
- Give evidence-based guidance for abstractions and dependencies.
- Set a clear autonomy and escalation boundary based on reversibility, consequence, and authorization.
- Remove unsupported thresholds and process rituals.
- Keep the dependency reference and its regression assertions aligned with the skill's current role and verified stamp.

### Non-Goals
- Define universal engineering priorities or new project invariants.
- Change user authorization or repository rules.
- Add automated enforcement, decision logging, or calibration processes.
- Update unrelated dependency entries, skills, repository rules, or tests.

## Boundary Commitments

### This Spec Owns
- Wording and organization of `skills/design-principles/SKILL.md`.
- The `design-principles` and `empirical-research` per-skill references in `docs/skill-dependencies.md`.
- Regression assertions for those references and the dependency document's verification stamp in `tests/test_issue_skills.py`.

### Out of Boundary
- Project-specific principles that are not already documented.
- Changes to other skill bodies, unrelated dependency-document sections, unrelated tests, repository rules, or enforcement tooling.

### Allowed Dependencies
- Existing user instructions, repository instructions, and documented project principles as inputs to decisions.
- Existing skill authoring and repository conventions.

### Revalidation Triggers
- Changes to the repository's instruction precedence or authorization model.
- Expanding the skill's scope to other workflows or enforcement mechanisms.

## Architecture

### Existing Architecture Analysis
The target is a standalone Markdown skill. It has no runtime interfaces or external dependencies. The design keeps the existing skill entry point and purpose, replacing only its decision guidance.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Source guidance with a focused dependency-reference and regression-check update.
- **Domain boundary**: The skill describes how agents make decisions; project instructions remain authoritative for project-specific constraints. The dependency reference describes the skill, and tests check that description and its verification stamp.
- **Existing patterns preserved**: Skill frontmatter and the current design/architecture/tradeoff trigger; the existing Markdown dependency reference and unittest suite.
- **New components**: None; the work updates existing documents and tests.
- **Steering compliance**: No `.kiro/steering/` files exist. Applicable repository and user instructions supply project context.

## File Structure Plan

### Modified Files
- `skills/design-principles/SKILL.md` — Replace placeholder invariants, fixed thresholds, conflated escalation examples, and unsupported process rituals with the approved decision framework.
- `docs/skill-dependencies.md` — Update the design-principles description and its empirical-research relationship; state that design-principles has no declared external prerequisites.
- `tests/test_issue_skills.py` — Align dependency-description assertions and check the exact verified base commit `e87cbe38605e8bebd03e4a45b413301940d1e35d` and date `2026-12-30`.

## Requirements Traceability

| Requirement | Summary | Design element |
|---|---|---|
| 1.1 | Follow applicable guidance | Guidance source and precedence in the skill |
| 1.2 | Do not invent principles | Explicit fallback when no project principle is documented |
| 1.3 | Keep examples illustrative | Example labeling and qualification |
| 2.1 | Evaluate design choices from evidence | Tradeoff guidance based on concrete need, maintenance cost, and conventions |
| 2.2 | Avoid arbitrary thresholds | No call-site count or equivalent universal cutoff |
| 3.1 | Act autonomously on authorized reversible choices | Routine decision guidance |
| 3.2 | Escalate consequential or unauthorized choices | Stop-and-ask criteria |
| 3.3 | Explain consequence and reversibility | Illustrative examples with a material-effect boundary |
| 4.1 | Avoid unsupported rituals | No mandatory logs or calendar calibration without a documented project need |
| 5.1 | Keep the design-principles reference current | Updated per-skill reference describes the current guidance |
| 5.2 | State external prerequisites accurately | Reference states no declared external prerequisites |
| 5.3 | Keep the downstream relationship accurate | empirical-research reference describes the current dependency |
| 6.1 | Check dependency documentation parity | Regression assertions cover current role and prerequisite wording |
| 6.2 | Check verification stamp consistency | Regression assertion checks the full base commit `e87cbe38605e8bebd03e4a45b413301940d1e35d` and date `2026-12-30` |

## Components and Interfaces

| Component | Intent | Requirement coverage | Dependencies |
|---|---|---|---|
| Design principles skill | Guide agent decisions using documented context and evidence | 1.1–1.3, 2.1–2.2, 3.1–3.3, 4.1 | User instructions, repository instructions, documented project principles |
| Dependency reference | Describe the skill's current role and prerequisites | 5.1–5.3 | Design principles skill, empirical-research skill |
| Dependency regression checks | Detect drift between the dependency reference and its expected stamp | 6.1–6.2 | Dependency reference, unittest suite |

The components are existing documents and a regression test; they introduce no API, data, or runtime contract.

## Testing Strategy

- Review the modified skill and both dependency-reference sections against each requirement and acceptance criterion.
- Confirm no unresolved template placeholders remain.
- Confirm no universal call-site threshold, required per-edit log, calendar calibration, or superseded priority-ladder/invariants description remains.
- Confirm examples are labeled as illustrative and project-specific rules defer to documented sources.
- Run `python3 -m unittest discover -s tests -p 'test_*.py'` and confirm inventory, dependency-reference, and exact full-SHA/date stamp assertions pass.
