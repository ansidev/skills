# Requirements Document

## Introduction
The repository still keeps 28 historical specification folders under `docs/specs/`, while the canonical Kiro layout used by `kiro-*` and the updated `kp-issue` plan/start workflow is `.kiro/specs/<feature>/`. This feature migrates every safely movable legacy spec folder into `.kiro/specs/` while preserving Git history, updates only narrow self-referential path references inside moved docs, and explicitly skips or defers folders that cannot be moved or verified safely. `rename.md` compatibility, `spec.json` schema normalization, and rewriting historical narrative are out of scope.

## Boundary Context
- **In scope**: all 28 `docs/specs/*` folders, relocation to `.kiro/specs/<same-folder-name>/`, Git-history preservation, narrow self-referential `docs/specs/<same-folder>` → `.kiro/specs/<same-folder>` updates inside moved markdown docs, skip/defer reporting for unsafe folders, and post-migration verification.
- **Out of scope**: `skills/kp-issue/commands/rename.md` updates, `spec.json` `name`/`feature_name` normalization, adding missing `spec.json`/`brief.md`/`research.md`, rewriting historical narrative or cross-spec references, `docs/settings/templates/specs/`, `kp-issue` plan/start command changes, Kanpal/worktree/host-runtime behavior.
- **Adjacent expectations**: `.kiro/specs/kp-issue-kiro-layout` already established `.kiro/specs/` as canonical and deferred bulk migration; `skills/kp-issue/commands/plan.md` already writes/verifies specs under `.kiro/specs/` and keeps an opportunistic `docs/specs/` migration rule; `skills/kp-issue/commands/start.md` already resolves approved specs under `.kiro/specs/`; `skills/kp-issue/commands/rename.md` still points at `docs/specs/` and remains a known deferred gap.

## Requirements

### Requirement 1: Single canonical spec tree
**Objective:** As a repository maintainer, I want all safely movable legacy spec folders to live under `.kiro/specs/`, so that consumers use one canonical specification location.

#### Acceptance Criteria
1. When the migration completes, the repository shall contain no non-deferred folders under `docs/specs/`.
2. When the migration completes, every non-deferred former `docs/specs/<folder>` shall exist at `.kiro/specs/<folder>` with the same folder name.
3. While a destination `.kiro/specs/<folder>` already exists, the migration shall not overwrite it and shall classify that folder as skipped or deferred.

### Requirement 2: Git history and content preservation
**Objective:** As a repository maintainer, I want moved spec folders to retain their Git history and file contents, so that the migration does not erase provenance or alter historical records beyond approved path updates.

#### Acceptance Criteria
1. The migration shall preserve Git history for every moved folder so that `git log --follow` can trace moved files at their new `.kiro/specs/` paths.
2. The migration shall keep moved file contents byte-identical except for approved self-referential path updates.
3. If a folder contains untracked, ignored, symlinked, submodule, nested-repository, or otherwise unsafe content, the migration shall skip or defer that folder and report the reason.

### Requirement 3: Narrow self-referential path updates
**Objective:** As a specification reader, I want moved docs to point at their own new location when they reference their former `docs/specs/` path, so that self-references remain usable without rewriting history.

#### Acceptance Criteria
1. When a moved spec document contains a `docs/specs/<same-folder>` path reference, the migration shall update it to `.kiro/specs/<same-folder>`.
2. The migration shall leave historical narrative, cross-spec references, and references to missing or non-moved folders unchanged.

### Requirement 4: Safe skip/defer behavior
**Objective:** As a repository maintainer, I want unsafe or unverifiable folders to be skipped or deferred explicitly, so that a partial migration never looks complete by accident.

#### Acceptance Criteria
1. If a folder cannot be moved or verified safely, the migration shall leave it unchanged and report it as skipped or deferred with a reason.
2. When the migration finishes, it shall report the moved, skipped, and deferred folder lists.

### Requirement 5: Post-migration verification
**Objective:** As a repository maintainer, I want evidence that the migration is complete and did not break repository contracts, so that `.kiro/specs/` can be trusted as the canonical spec tree.

#### Acceptance Criteria
1. When the migration is considered complete, `python3 -m unittest discover -s tests -p 'test_*.py'` shall pass in the issue worktree.
2. When the migration is considered complete, a repo-wide `docs/specs` reference sweep shall show no unintended live dependency on `docs/specs/` remaining, except the explicitly deferred `skills/kp-issue/commands/rename.md` contract and historical mentions.
3. When the migration is considered complete, `git log --follow` evidence shall be provided for representative moved folders.
