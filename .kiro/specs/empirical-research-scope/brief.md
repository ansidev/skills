# Brief: empirical-research-scope

## Problem

People using the `empirical-research` skill are required to browse, experiment on real repository data, and produce a six-line decision memo for every new ask. This makes routine work costly and treats research steps as mandatory even when they cannot affect the decision.

## Current State

`skills/empirical-research/SKILL.md` applies its requirements unconditionally. It requires reading standing skills, writing a quantified hypothesis, checking live primary sources, running an experiment on real data, and limiting the decision memo to six lines.

## Desired Outcome

Users and agents can tell when evidence gathering is warranted, skip research for routine work that does not depend on uncertain tradeoffs or current external facts, and report what is observed, inferred, or unsupported. Experiments occur only when a measurable decision, suitable real data, and a feasible check are present. Applicable research has a concise default memo that can include needed evidence and limitations.

## Approach

Update the existing `empirical-research` skill as one scope-aware workflow. State concrete applicability triggers and skip/stop criteria first, then make source checks, experiments, evidence labels, and memo output proportional to the decision. Keep each obligation conditional on relevance and feasibility. This keeps one cohesive skill boundary and directly covers the issue's acceptance criteria.

## Scope

- **In**: applicability and skip/stop criteria; evidence and uncertainty language; feasible experiment criteria; concise and flexible decision memo expectations.
- **Out**: changes to `design-principles`, `project-goals`, or other skills; adding research tools or dependencies; requiring experiments when suitable data or a feasible check is absent.

## Boundary Candidates

- Decide whether the ask materially depends on uncertain tradeoffs or current external facts.
- Select and label evidence appropriate to the decision.
- Decide whether an experiment is feasible and useful for the decision.
- Summarize applicable research with evidence and limitations at a useful length.

## Out of Boundary

- Editing standing principle or goal documents as part of this spec. A finding may justify a separately requested change, but proposing such an edit is not a required closing step.
- Prescribing a specific research tool, benchmark framework, or quantitative improvement threshold for every ask.
- Inventing repository data or treating unavailable evidence as measured.

## Upstream / Downstream

- **Upstream**: The user's ask and any relevant project guidance or primary sources.
- **Downstream**: Agents and users deciding whether to research, experiment, and communicate a recommendation.

## Existing Spec Touchpoints

- **Extends**: None; no existing spec covers this skill's scope-aware research workflow.
- **Adjacent**: Existing project goal and design principle skills may inform applicable work, but this spec does not modify them.

## Constraints

The guidance must remain useful for routine tasks, distinguish evidence from inference without forcing a research report on every response, and never invent data. No new technical dependencies are needed.
