# Brief: design-principles-decision-framework

## Problem
Agents using the design-principles skill encounter placeholder text and universal rules that can conflict with actual repository guidance. This can lead them to invent project preferences, apply arbitrary abstraction thresholds, or ask the user about routine reversible choices.

## Current State
`skills/design-principles/SKILL.md` currently defines a fixed priority ladder, asks agents to supply project invariants, forbids abstractions unless they serve two or more call sites, requires a one-line log for reversible choices, and prescribes a calendar-based calibration loop. Its escalation examples mix different decision types.

## Desired Outcome
The skill provides concise, actionable decision guidance that follows documented project principles and repository rules, treats examples as examples, uses evidence about maintenance costs and conventions for abstraction and dependency choices, and reserves user questions for consequential decisions outside existing authorization. The dependency reference describes the updated skill accurately, and regression checks agree with its prerequisite declaration and verified stamp.

## Approach
Rewrite the skill as an evidence-based decision framework. Use available project guidance as the source of project-specific rules; when none is documented, do not invent one. Give concrete criteria for routine reversible edits and consequential decisions, and remove universal thresholds and rituals that lack a demonstrated project need.

## Scope
- **In**: Update `skills/design-principles/SKILL.md`, the `design-principles` and `empirical-research` sections of `docs/skill-dependencies.md`, and related regression assertions in `tests/test_issue_skills.py`.
- **Out**: Changes to other skill bodies, unrelated dependency entries/tests, repository-wide rules, or enforcement tooling.

## Boundary Candidates
- Source and precedence of project-specific principles.
- Evidence-based evaluation of abstractions and dependencies.
- Decision and escalation criteria based on reversibility, consequence, and authorization.
- Consistency between the skill, its dependency reference, and regression assertions.

## Out of Boundary
- Establishing new project invariants or founder preferences.
- Updating other skills or unrelated dependency and regression documentation.
- Adding enforcement tooling, per-edit logs, or scheduled calibration processes.

## Upstream / Downstream
- **Upstream**: Existing repository instructions and documented project principles.
- **Downstream**: Agents loading this skill before design, architecture, or tradeoff decisions.

## Existing Spec Touchpoints
- **Extends**: The existing design-principles decision-framework spec.
- **Adjacent**: Other agent guidance in `skills/` and repository instructions; this spec owns only the named design-principles guidance, dependency-reference sections, and their regression assertions.

## Constraints
Keep the skill concise and usable across projects. Preserve its existing purpose while making project-specific guidance conditional on evidence available in the repository or user instructions.
