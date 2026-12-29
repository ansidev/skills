# Brief: actionable-project-goals

## Problem
Agents using `skills/project-goals/SKILL.md` encounter unfilled project-specific placeholders, unsupported example thresholds and commands, and fixed verification quotas. The skill can lead them to invent project facts or apply arbitrary verification effort. The repository's dependency inventory and parity tests also still expect 11 local skills although `skills/` now contains 14.

## Current State
The skill requires project-specific metrics, pass bars, and eval commands without a configured-project fallback. It also prescribes a fixed 70% verification allocation and unconditional raw-proof requirements. `docs/skill-dependencies.md` and its parity assertions still describe an 11-skill inventory; the current local skill inventory contains 14 directories. No other Kiro spec or steering document covers this work.

## Desired Outcome
The skill directs agents to use documented project goals and measurable scorecards when available, clearly separates project-level scorecards from task-level verification, and provides useful guidance when relevant metrics or evals are absent. Verification expectations are concrete and proportional to change scope and risk. The dependency inventory lists the current 14 local skills and its parity assertions match that inventory. The canonical tests pass.

## Approach
Revise the existing skill around documented context and proportional verification. State explicitly that agents must not invent goals, targets, commands, or user flows; label any examples as illustrative; and explain how to proceed when no relevant metric or eval exists. Align `docs/skill-dependencies.md` and its inventory assertions with the current skill directories, using each skill's declared dependencies and the repository's configured install states. This addresses the approved scope without changing `config.yaml` or unrelated skill content.

## Scope
- **In**: Revise the agent guidance in `skills/project-goals/SKILL.md`; align the inventory and dependency descriptions in `docs/skill-dependencies.md` to all 14 local skill directories; update `tests/test_issue_skills.py` inventory parity assertions.
- **Out**: Configure metrics or evals for a particular project; add commands, user flows, or numeric targets not documented by a project; change `config.yaml` installation behavior or unrelated skill workflows.

## Boundary Candidates
- Project-level goals and scorecards documented by a repository.
- Task-level verification selected for the change and its risk.
- Guidance for projects or subsystems without configured measurements.
- The `skills/` directory, dependency inventory document, and parity assertions agreeing on the current local skill set.

## Out of Boundary
- Selecting project-specific goals, metrics, pass bars, eval commands, or autonomy thresholds.
- Changing `config.yaml` installation behavior or changing the contents of other skill instructions.

## Upstream / Downstream
- **Upstream**: Repository documentation and configured scorecards/evals, when present.
- **Downstream**: Agents applying project-goals guidance while planning, implementing, and verifying work.

## Existing Spec Touchpoints
- **Extends**: None.
- **Adjacent**: `skills/empirical-research/SKILL.md` references `/project-goals`; preserve that skill's ability to consume the revised guidance.

## Constraints
Keep the skill actionable when project-specific data is absent. Examples must be clearly illustrative unless verified against the current repository. Avoid arbitrary numerical thresholds and effort quotas. Preserve the skill's existing purpose and compact structure where practical.