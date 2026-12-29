# Design Document

## Overview
This change makes the existing project-goals skill useful across repositories with different levels of measurement maturity. Contributors and agents will use documented project outcomes and scorecards when available, while selecting task-level evidence according to the behavior changed and its risk. It also aligns the dependency inventory and its tests with the repository's 14 current local skill directories.

### Goals
- Direct readers to documented project context and prohibit invented project facts.
- Distinguish ongoing project scorecards from per-task verification.
- Give actionable instructions when relevant metrics or evals are absent.
- Make verification expectations concrete and proportional without fixed effort quotas.
- Keep local skill inventory documentation and parity assertions aligned with `skills/`.

### Non-Goals
- Configure project-specific goals, metrics, targets, eval commands, or autonomy policies.
- Add a new verification skill, tool, dependency, or repository-wide scorecard.
- Change `config.yaml` installation behavior or the content of other skill instructions.

## Boundary Commitments

### This Spec Owns
- The content and structure of `skills/project-goals/SKILL.md`.
- The current local-skill inventory and prerequisite descriptions in `docs/skill-dependencies.md`.
- The inventory and parity assertions in `tests/test_issue_skills.py`.
- Guidance for documented project goals, scorecards, missing measurements, task checks, and examples.

### Out of Boundary
- Selecting or maintaining any repository's actual goals, targets, pass bars, commands, flows, or autonomy thresholds.
- Rewriting `skills/empirical-research/SKILL.md` or other consumers unless required to preserve the existing reference.
- Running or defining project-specific evals.

### Allowed Dependencies
- Repository documentation and configured scorecards/evals as evidence when they exist.
- Existing local references to the `project-goals` skill.
- No new runtime or package dependencies.

### Revalidation Triggers
- Renaming the project-goals skill or changing how local skills reference it.
- Adding, removing, or renaming a directory under `skills/`.
- Changing declared prerequisites in a local skill or `config.yaml` local installation state.
- Adding project-specific targets, eval commands, or autonomy policy to the shared skill.
- Changing the boundary between ongoing scorecards and task-level verification.

## Architecture

### Existing Architecture Analysis
`project-goals` is a standalone Markdown skill loaded as instructions for agent behavior. `empirical-research` names it as a prerequisite. `docs/skill-dependencies.md` documents 11 local skills while the sorted `skills/` inventory contains 14; `tests/test_issue_skills.py` compares matrix and per-skill headings dynamically but hard-codes the old count and document statements. The local config block has seven entries marked installed and four marked uninstalled; `design-principles`, `empirical-research`, and `project-goals` are not listed. The expanded change updates guidance, inventory documentation, and its parity tests without changing installation behavior.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Extend the existing agent-executable skill instructions and align the existing dependency inventory/tests; no new runtime component or dependency.
- **Domain boundary**: The skill defines reusable guidance. The inventory document reports directory and dependency facts; tests enforce parity. Individual repositories remain authoritative for their project-specific goals and measurements.
- **Existing pattern preserved**: Keep the `project-goals` skill name and path; keep the dependency doc's sorted inventory, summary matrix, and per-skill reference pattern.
- **Steering compliance**: Do not state unsupported project facts as universal requirements; derive installed states from `config.yaml` and skill prerequisites from each `SKILL.md`.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Skill and inventory content | Markdown, existing repository convention | Agent guidance and maintainer dependency inventory | No new runtime dependency |
| Inventory parity tests | Python `unittest`, existing repository suite | Verify document rows/headings and inventory counts | Keep the existing wt-github-pr dependency checks |

## File Structure Plan

### Directory Structure
```text
skills/
├── design-principles/SKILL.md — source for its dependency entry
├── empirical-research/SKILL.md — source for its sibling-skill dependencies
└── project-goals/SKILL.md — project outcome, scorecard, missing-measurement, and task verification guidance

docs/skill-dependencies.md — all local skill inventory, dependency matrix, per-skill entries, counts, and verification stamp
tests/test_issue_skills.py — current inventory count and parity assertions
```

### Modified Files
- `skills/project-goals/SKILL.md` — revise the agent-executable instructions: replace unresolved placeholders and unsupported universal examples with documented-context rules; explain missing metrics; distinguish scorecards from task checks; scale verification by scope and risk.
- `docs/skill-dependencies.md` — add the three missing inventory rows and per-skill entries; update counts, report the three directories omitted from local config distinctly from explicit uninstalled entries, and refresh the verification stamp.
- `tests/test_issue_skills.py` — replace stale 11-skill assertions with the current 14-skill count and 14-skill document statements; retain wt-github-pr dependency checks.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Use documented values and identify sources | Project-goals skill guidance | Skill document | None |
| 1.2 | Do not invent missing project values | Project-goals skill guidance | Skill document | None |
| 1.3 | Remove unresolved placeholders | Project-goals skill document | Markdown content | None |
| 2.1 | Describe ongoing scorecards | Scorecard guidance | Skill document | None |
| 2.2 | Describe task-level evidence | Verification guidance | Skill document | None |
| 2.3 | Do not require every task to pass every scorecard | Boundary guidance | Skill document | None |
| 3.1 | State when a metric or eval is unavailable | Missing-measurement guidance | Skill document | None |
| 3.2 | Use other relevant evidence when measurements are absent | Verification guidance | Skill document | None |
| 3.3 | Label unverified examples illustrative | Example guidance | Skill document | None |
| 4.1 | Check changed behavior and relevant callers or failure paths | Verification guidance | Skill document | None |
| 4.2 | Permit focused checks for limited, low-risk tasks | Risk-proportional guidance | Skill document | None |
| 4.3 | Add relevant integration, regression, or operational checks for broader or higher-risk tasks | Risk-proportional guidance | Skill document | None |
| 4.4 | Remove universal effort percentages and unsupported pass bars | Verification guidance | Skill document | None |
| 5.1 | List all local skill directories in order exactly once | Dependency inventory | Markdown inventory | None |
| 5.2 | Document the three missing skills' prerequisites accurately | Dependency inventory | Skill references | None |
| 5.3 | Keep skill and configured-install counts aligned | Dependency inventory | `skills/`, `config.yaml` | None |
| 5.4 | Assert current 14-skill inventory parity and preserve wt-github-pr checks | Inventory parity tests | Python unittest suite | None |
| 5.5 | Record base commit and verification date | Dependency inventory | Verification stamp | None |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Project-goals skill | Agent instruction | Direct agent behavior for using documented project goals and verifying tasks proportionally | 1.1–1.3, 2.1–2.3, 3.1–3.3, 4.1–4.4 | Repository context (P1) | Executable skill instructions |
| Skill dependency inventory | Repository documentation | Describe local skill prerequisites, ordering, configured installation, and verification point | 5.1–5.3, 5.5 | Current skill directories, `config.yaml` | Markdown document |
| Inventory parity tests | Test suite | Catch stale inventory order, count, and document references | 5.4 | Skill dependency inventory | Python unittest |

### Skill Dependency Inventory

| Field | Detail |
|-------|--------|
| Intent | Keep the summary matrix and per-skill entries aligned with local skill directories and declared dependencies |
| Requirements | 5.1–5.3, 5.5 |

**Responsibilities & Constraints**
- Exclude only the shared `skills/lib/` directory from local skill inventory.
- Describe declared prerequisites from each skill's own instructions.
- Report configured installed counts from `config.yaml`; distinguish directories omitted from the local config from entries explicitly marked uninstalled; do not change configuration.
- Keep the inventory verification stamp tied to the checked base commit and date.

### Inventory Parity Tests

| Field | Detail |
|-------|--------|
| Intent | Detect mismatch between current local skill directories and dependency documentation |
| Requirements | 5.4 |

**Responsibilities & Constraints**
- Compare ordered matrix rows and per-skill headings with the directory-derived inventory.
- Assert the current expected count of 14 and update document count statements.
- Preserve assertions for wt-github-pr's shared binary and sibling dependency claims.

### Guidance Document

| Field | Detail |
|-------|--------|
| Intent | Agent-executable instructions for applying project goals and choosing task verification |
| Requirements | 1.1–1.3, 2.1–2.3, 3.1–3.3, 4.1–4.4 |

**Responsibilities & Constraints**
- Keep project-level scorecards and task-level verification conceptually distinct.
- Treat relevant repository documentation as the source for project-specific values.
- When project evidence is absent, say so and select other evidence appropriate to the change; do not fabricate a metric or command.
- Keep examples clearly illustrative unless verified against the current repository.
- Do not prescribe fixed verification percentages or unsupported universal thresholds.

**Dependencies**
- Inbound: `skills/empirical-research/SKILL.md` references `/project-goals` (P1).
- Outbound: Relevant repository documentation and configured measurements, when available (P1).
- External: None.

**Implementation Notes**
- Integration: Preserve the skill name and path used by the existing consumer.
- Validation: Check each issue acceptance criterion against the edited skill and confirm no unresolved placeholders or unsupported examples remain.
- Risks: Guidance that only removes fixed quotas could imply verification is optional; explicitly require evidence matched to changed behavior and risk.

## Testing Strategy

- Behavior review: map requirements 1–4 to explicit instructions in `skills/project-goals/SKILL.md`; inspect representative configured and unconfigured project cases against those instructions.
- Boundary review: confirm project scorecards are not imposed as per-task pass conditions and no repository-specific values are invented.
- Compatibility review: confirm `skills/empirical-research/SKILL.md` retains its references to `design-principles` and `project-goals`.
- Inventory review: confirm the matrix and per-skill headings match the 14 sorted skill directories, excluding `lib/`, and that the three added prerequisites match their skill sources.
- Config review: confirm seven local skills are explicitly marked installed, four explicitly uninstalled, and three inventory directories are omitted from the local block; document these states without changing installation behavior.
- Test: run `python3 -m unittest discover -s tests -p 'test_*.py'`; confirm the inventory parity tests and full canonical suite pass.
- Stamp review: confirm the dependency document records the base commit and date used for verification.
