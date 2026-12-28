# Requirements Document

## Introduction
The `kp-issue` plan and start workflows still reference the legacy `docs/specs/` and `docs/steering/` layout, while the kiro-* skill family creates and reads specifications under `.kiro/specs/<feature>/` and `.kiro/steering/`. This feature updates the two command instruction files so specification work uses the `.kiro` layout, adds an opportunistic migration rule for specs still under `docs/specs/`, and keeps the repository contract tests passing. `rename.md` and bulk migration of historical specs are explicitly out of scope.

## Boundary Context
- **In scope**: path references and verification rules inside `skills/kp-issue/commands/plan.md` and `skills/kp-issue/commands/start.md`; the opportunistic `docs/specs/` → `.kiro/specs/` migration rule; unittest verification.
- **Out of scope**: `rename.md` spec-folder logic (known gap: it will not find specs under `.kiro/specs/` until a follow-up issue), bulk migration of the existing `docs/specs/` folders, changes to kiro-* skills, host-runtime, or Kanpal behavior.
- **Adjacent expectations**: kiro-discovery writes `brief.md`/`roadmap.md` under `.kiro/`; kiro-spec-init creates `spec.json` under `.kiro/specs/<feature>/`; `tests/test_issue_skills.py` contract assertions must keep passing.

## Requirements

### Requirement 1: plan.md consumes discovery output from the .kiro layout
**Objective:** As a kp-issue planning agent, I want plan.md to read discovery output from `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md`, so that the brief produced by kiro-discovery is actually found.

#### Acceptance Criteria
1. When plan.md step 5 consumes discovery output, the kp-issue plan workflow shall read `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md`.
2. The kp-issue plan workflow shall not direct specification work to `docs/specs/` or `docs/steering/` except inside the legacy-migration rule.

### Requirement 2: plan.md verification requires spec files under .kiro/specs/
**Objective:** As a kp-issue planning agent, I want the pre-todo verification to require spec files under `.kiro/specs/<feature>/`, so that the issue only advances when the kiro-layout spec is complete and approved.

#### Acceptance Criteria
1. When plan.md verifies files and approvals before moving the issue to `todo`, the kp-issue plan workflow shall require `spec.json`, `requirements.md`, `design.md`, and `tasks.md` under `.kiro/specs/<feature>/`.
2. The kp-issue plan workflow shall require `approvals.requirements`, `approvals.design`, and `approvals.tasks` to be `generated: true` and `approved: true` in that `spec.json`, unchanged from current behavior.

### Requirement 3: start.md locates the approved spec under .kiro/specs/
**Objective:** As a kp-issue implementation agent, I want start.md to find the approved specification under `.kiro/specs/<feature>/`, so that implementation begins from the spec that planning produced.

#### Acceptance Criteria
1. When start.md performs its specification handoff, the kp-issue start workflow shall locate the approved spec under `.kiro/specs/<feature>/` by `spec.json` `approvals.tasks.approved` being `true`.
2. If no directory under `.kiro/specs/` matches, or more than one could, the kp-issue start workflow shall stop and ask the user which directory to use, unchanged from current behavior.

### Requirement 4: Opportunistic migration of legacy spec folders
**Objective:** As a kp-issue planning agent, I want specs still under `docs/specs/` moved into `.kiro/specs/` before use, so that in-flight issues planned before this change keep working without a bulk migration.

#### Acceptance Criteria
1. When planning encounters a spec for the issue still located under `docs/specs/`, the kp-issue plan workflow shall move it to `.kiro/specs/` with `git mv` inside the issue worktree before use.
2. When no `docs/specs/` spec exists for the issue, the kp-issue plan workflow shall proceed with `.kiro/specs/` without error.

### Requirement 5: Repository contract tests keep passing
**Objective:** As a repository maintainer, I want the existing unittest suite to pass after the path updates, so that the skill contract remains verified.

#### Acceptance Criteria
1. When `python3 -m unittest discover -s tests` runs in the issue worktree after the edits, the test suite shall pass.
