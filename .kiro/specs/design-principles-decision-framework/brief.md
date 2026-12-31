# Brief: design-principles-decision-framework

## Problem
Agents using the design-principles skill encounter placeholder text and universal rules that can conflict with actual repository guidance. This can lead them to invent project preferences, apply arbitrary abstraction thresholds, or ask the user about routine reversible choices.

## Current State
`skills/design-principles/SKILL.md` currently defines a fixed priority ladder, asks agents to supply project invariants, forbids abstractions unless they serve two or more call sites, requires a one-line log for reversible choices, and prescribes a calendar-based calibration loop. Its escalation examples mix different decision types.

## Desired Outcome
The skill provides concise, actionable decision guidance that follows documented project principles and repository rules, treats examples as examples, uses evidence about maintenance costs and conventions for abstraction and dependency choices, and reserves user questions for consequential decisions outside existing authorization.

## Approach
Rewrite the skill as an evidence-based decision framework. Use available project guidance as the source of project-specific rules; when none is documented, do not invent one. Give concrete criteria for routine reversible edits and consequential decisions, and remove universal thresholds and rituals that lack a demonstrated project need.

## Scope
- **In**: Replace the content of `skills/design-principles/SKILL.md` to satisfy ASK-50's acceptance criteria.
- **Out**: Changes to other skills, repository-wide rules, or tooling.

## Boundary Candidates
- Source and precedence of project-specific principles.
- Evidence-based evaluation of abstractions and dependencies.
- Decision and escalation criteria based on reversibility, consequence, and authorization.

## Out of Boundary
- Establishing new project invariants or founder preferences.
- Adding enforcement tooling, per-edit logs, or scheduled calibration processes.

## Upstream / Downstream
- **Upstream**: Existing repository instructions and documented project principles.
- **Downstream**: Agents loading this skill before design, architecture, or tradeoff decisions.

## Existing Spec Touchpoints
- **Extends**: None identified.
- **Adjacent**: Other agent guidance in `skills/` and repository instructions; this spec owns only the design-principles skill.

## Constraints
Keep the skill concise and usable across projects. Preserve its existing purpose while making project-specific guidance conditional on evidence available in the repository or user instructions.
