# Design Document

## Overview
This feature migrates the repository's legacy `docs/specs/*` specification tree into the canonical `.kiro/specs/` layout while preserving Git history and leaving historical spec content intact. It is a repository-maintenance migration, not a runtime feature: the deliverable is a moved directory tree, a narrow set of self-referential path updates inside moved markdown files, and verification evidence that the canonical spec location is now `.kiro/specs/`.

Users are repository maintainers and agents running `kp-issue`/`kiro-*` workflows. The impact is that all non-deferred spec folders become addressable under `.kiro/specs/<folder>/`, while `docs/specs/` is emptied or removed. The known `rename.md` gap becomes active for migrated specs and remains explicitly deferred.

### Goals
- Relocate every safely movable `docs/specs/*` folder to `.kiro/specs/<same-folder-name>/` with history preserved.
- Update only self-referential `docs/specs/<same-folder>` literals inside each moved folder's own files.
- Report moved, skipped, and deferred folders with reasons.
- Verify the result with the repository's standard test command, reference sweeps, and `git log --follow` evidence.

### Non-Goals
- Updating `skills/kp-issue/commands/rename.md` for `.kiro/specs/`.
- Normalizing `spec.json` schema drift (`name` vs `feature_name`) or backfilling missing `spec.json`/`brief.md`/`research.md`.
- Rewriting historical narrative, cross-spec references, or references to missing folders.
- Migrating `docs/settings/templates/specs/` or changing `kp-issue` plan/start behavior.
- Adding a permanent migration script or reusable tooling.

## Boundary Commitments

### This Spec Owns
- Classification of the 28 existing `docs/specs/*` folders as movable, skipped, or deferred.
- History-preserving relocation of approved folders to `.kiro/specs/<same-folder-name>/`.
- Removal of `docs/specs/` when no deferred folders remain.
- Boundary-aware self-referential path updates inside moved markdown files.
- Migration verification and moved/skipped/deferred reporting.

### Out of Boundary
- `skills/kp-issue/commands/rename.md` and any other live command contract.
- Kiro spec schema validity for folders that lack `spec.json`.
- Cross-spec reference repair, historical narrative rewriting, and missing-folder references.
- Kanpal issue state, worktree lifecycle, host-runtime behavior, and release processes.

### Allowed Dependencies
- Git CLI for tracked-file moves and history verification.
- Repository markdown files under `docs/specs/` and `.kiro/specs/`.
- The repository test command `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Read-only inspection commands such as `rg`, `find`, `git status`, `git ls-files`, and `git log --follow`.

### Revalidation Triggers
- A new `docs/specs/*` folder appears before implementation.
- A `.kiro/specs/<folder>` destination collision appears before implementation.
- `rename.md` is updated to support `.kiro/specs/` in parallel, changing the deferred-gap assumption.
- Requirements are interpreted to include cross-spec reference rewriting or metadata normalization.

## Architecture

### Existing Architecture Analysis
The repository already treats `.kiro/specs/<feature>/` as the canonical spec location: `kiro-discovery` writes briefs there, `kiro-spec-init` creates `spec.json` there, `kp-issue plan` verifies specs there, and `kp-issue start` resolves approved specs there. The legacy `docs/specs/` tree is residual output from before that layout. This design preserves that boundary by moving folders, not by changing consumers.

### Architecture Pattern & Boundary Map
Selected pattern: procedural migration with staged validation. The migration is intentionally not a service or library; it is a bounded repository operation with four stages: inventory/safety, move, narrow reference update, and verification/reporting.

```mermaid
flowchart LR
  Inventory[Inventory and safety gate] --> Move[Git move executor]
  Move --> Update[Self reference updater]
  Update --> Verify[Verification reporter]
  Verify -->|fail| Rollback[Rollback or defer]
  Verify -->|pass| Done[Migration complete]
```

- Domain/feature boundary: filesystem spec tree only.
- Existing patterns preserved: `git mv` history preservation, markdown-as-specs, unittest verification.
- New components rationale: four procedural stages are separated so safety checks, irreversible-looking moves, content edits, and verification can be reviewed independently.
- Steering compliance: no runtime architecture is introduced; repository conventions in `AGENTS.md` remain authoritative.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Repository / VCS | Git | History-preserving folder moves and `git log --follow` evidence | Use `git mv`; no history rewrite |
| Documentation | Markdown | Moved spec content plus narrow path updates | Preserve bytes except approved replacements |
| Verification | Python unittest, ripgrep, Git | Standard tests, reference sweeps, rename evidence | `python3 -m unittest discover -s tests -p 'test_*.py'` |

## File Structure Plan

### Directory Structure
```
docs/specs/                         # legacy tree; emptied for moved folders, removed if empty
.kiro/specs/
├── kp-issue-kiro-layout/           # existing spec; untouched
├── legacy-specs-kiro-migration/    # this spec's planning artifacts
├── ASK-2/ ... wt-github-pr/        # moved legacy folders, same names
```

### Moved Folders
Every non-deferred folder moves from `docs/specs/<folder>/` to `.kiro/specs/<folder>/`:

| Source | Destination | Notes |
|--------|-------------|-------|
| `docs/specs/ASK-2/` | `.kiro/specs/ASK-2/` | pre-`spec.json` archive |
| `docs/specs/ASK-3/` | `.kiro/specs/ASK-3/` | pre-`spec.json` archive |
| `docs/specs/ASK-4/` | `.kiro/specs/ASK-4/` | pre-`spec.json` archive |
| `docs/specs/ASK-5/` | `.kiro/specs/ASK-5/` | pre-`spec.json` archive |
| `docs/specs/ASK-6/` | `.kiro/specs/ASK-6/` | pre-`spec.json` archive |
| `docs/specs/ASK-8/` | `.kiro/specs/ASK-8/` | pre-`spec.json` archive |
| `docs/specs/ASK-10/` | `.kiro/specs/ASK-10/` | pre-`spec.json` archive; self-references |
| `docs/specs/ASK-12/` | `.kiro/specs/ASK-12/` | pre-`spec.json` archive |
| `docs/specs/ASK-14/` | `.kiro/specs/ASK-14/` | pre-`spec.json` archive |
| `docs/specs/ASK-15/` | `.kiro/specs/ASK-15/` | pre-`spec.json` archive; self-references |
| `docs/specs/ASK-16/` | `.kiro/specs/ASK-16/` | pre-`spec.json` archive |
| `docs/specs/ASK-20/` | `.kiro/specs/ASK-20/` | pre-`spec.json` archive |
| `docs/specs/ASK-21/` | `.kiro/specs/ASK-21/` | pre-`spec.json` archive |
| `docs/specs/ASK-28/` | `.kiro/specs/ASK-28/` | `spec.json`; self-references |
| `docs/specs/ASK-29/` | `.kiro/specs/ASK-29/` | `spec.json`; self-references |
| `docs/specs/ASK-30/` | `.kiro/specs/ASK-30/` | `spec.json`; self-references |
| `docs/specs/ASK-33/` | `.kiro/specs/ASK-33/` | `spec.json`; self-references |
| `docs/specs/ASK-34/` | `.kiro/specs/ASK-34/` | `spec.json`; self-references |
| `docs/specs/ASK-35/` | `.kiro/specs/ASK-35/` | `spec.json`; self-references |
| `docs/specs/ASK-36/` | `.kiro/specs/ASK-36/` | `spec.json`; self-references |
| `docs/specs/ASK-37/` | `.kiro/specs/ASK-37/` | `spec.json`; self-references |
| `docs/specs/ask-39-finish-auto-approval/` | `.kiro/specs/ask-39-finish-auto-approval/` | `spec.json` |
| `docs/specs/issue-planning-recursion/` | `.kiro/specs/issue-planning-recursion/` | `spec.json` |
| `docs/specs/knowledge-recording-improvements/` | `.kiro/specs/knowledge-recording-improvements/` | `spec.json`; missing `brief.md`/`research.md` |
| `docs/specs/kp-issue-agent-portability/` | `.kiro/specs/kp-issue-agent-portability/` | `spec.json` |
| `docs/specs/skill-dependencies/` | `.kiro/specs/skill-dependencies/` | `spec.json`; tasks unapproved; self-references |
| `docs/specs/wsm-host-runtime-contract/` | `.kiro/specs/wsm-host-runtime-contract/` | `spec.json` |
| `docs/specs/wt-github-pr/` | `.kiro/specs/wt-github-pr/` | `spec.json`; self-references |

### Modified Files
- `.kiro/specs/<folder>/**/*.md` for the 12 folders with self-references (`ASK-10`, `ASK-15`, `ASK-28`, `ASK-29`, `ASK-30`, `ASK-33`, `ASK-34`, `ASK-35`, `ASK-36`, `ASK-37`, `skill-dependencies`, `wt-github-pr`) — replace only boundary-aware `docs/specs/<same-folder>` literals with `.kiro/specs/<same-folder>`.
- `docs/specs/` — removed only if empty after all non-deferred folders move; otherwise left for deferred folders.

### Component-to-File Mapping
- `InventoryAndSafetyGate` reads `docs/specs/*`, `.kiro/specs/*`, and Git index state; it writes no files.
- `GitMoveExecutor` mutates every Source → Destination pair in the Moved Folders table and may remove `docs/specs/`.
- `SelfReferenceUpdater` edits `.kiro/specs/<folder>/**/*.md` only for the 12 folders listed under Modified Files.
- `VerificationReporter` reads the moved tree, `tests/`, and Git history; it writes no repository files.

## System Flows

No runtime system flow exists. The migration flow is captured under Migration Strategy.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1 | Single canonical spec tree | InventoryAndSafetyGate, GitMoveExecutor | Move plan, `git mv` results | Migration flow |
| 2 | Git history and content preservation | InventoryAndSafetyGate, GitMoveExecutor, SelfReferenceUpdater | Safety classification, rename evidence, bounded replacements | Migration flow |
| 3 | Narrow self-referential path updates | SelfReferenceUpdater | Boundary-aware literal replacement contract | Migration flow |
| 4 | Safe skip/defer behavior | InventoryAndSafetyGate, VerificationReporter | Skip/defer report | Migration flow |
| 5 | Post-migration verification | VerificationReporter | Unittest result, reference sweep, `git log --follow` evidence | Migration flow |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies | Contracts |
|-----------|--------------|--------|--------------|------------------|-----------|
| InventoryAndSafetyGate | Migration planning | Classify folders and block unsafe moves | 1, 2, 4 | Git index, filesystem | Batch |
| GitMoveExecutor | Migration execution | Move approved folders with `git mv` | 1, 2 | InventoryAndSafetyGate output | Batch / Job |
| SelfReferenceUpdater | Content repair | Update only same-folder `docs/specs/` literals | 2, 3 | GitMoveExecutor output | Batch |
| VerificationReporter | Verification | Prove completion and report outcomes | 1, 2, 4, 5 | All prior stages | State |

### Migration Planning

#### InventoryAndSafetyGate

| Field | Detail |
|-------|--------|
| Intent | Produce the authoritative move/skip/defer plan before any mutation. |
| Requirements | 1.1, 1.3, 2.3, 4.1 |
| Owner / Reviewers | Implementation agent |

**Responsibilities & Constraints**
- Enumerate `docs/specs/*` and `.kiro/specs/*`.
- For each source folder, verify it is tracked, contains no symlinks/submodules/nested repos, has no ignored or untracked payload that would be left behind, and has no existing `.kiro/specs/<same-name>` destination.
- Emit `move[]`, `skip[]`, and `defer[]` with reasons; never mutate files.

**Dependencies**
- Inbound: none.
- Outbound: GitMoveExecutor — consumes only approved `move[]` entries (P0).
- External: Git CLI — tracked-file and ignore-status inspection (P0).

**Contracts**: Service [ ] / API [ ] / Event [ ] / Batch [x] / State [ ]

##### Batch / Job Contract
- Trigger: start of implementation after requirements/design/tasks approval.
- Input / validation: `docs/specs/*` folder names; destination absence; tracked-content checks.
- Output / destination: in-memory or task-noted plan `{ move: string[], skip: {folder, reason}[], defer: {folder, reason}[] }`.
- Idempotency & recovery: read-only; safe to rerun until mutation begins.

**Implementation Notes**
- Integration: runs first; blocks all later stages.
- Validation: plan must account for all 28 current folders or explicitly defer new ones.
- Risks: prefix-similar folder names must be treated as distinct exact names.

### Migration Execution

#### GitMoveExecutor

| Field | Detail |
|-------|--------|
| Intent | Relocate approved folders with Git rename semantics. |
| Requirements | 1.1, 1.2, 2.1, 2.2 |
| Owner / Reviewers | Implementation agent |

**Responsibilities & Constraints**
- For each approved folder, run an equivalent of `git mv docs/specs/<folder> .kiro/specs/<folder>`.
- Preserve folder names exactly; do not rename, normalize, or edit files during the move.
- After moves, remove `docs/specs/` only if it is empty; otherwise leave deferred folders in place.

**Dependencies**
- Inbound: InventoryAndSafetyGate — approved move list (P0).
- Outbound: SelfReferenceUpdater — moved folder set (P0).
- External: Git CLI — `git mv`, `git status` (P0).

**Contracts**: Service [ ] / API [ ] / Event [ ] / Batch [x] / State [ ]

##### Batch / Job Contract
- Trigger: non-empty approved `move[]` list.
- Input / validation: exact source/destination pairs; destination still absent at execution time.
- Output / destination: renamed directories under `.kiro/specs/`; empty `docs/specs/` removed when applicable.
- Idempotency & recovery: not idempotent after partial success; on failure, stop and report moved-so-far state rather than guessing rollback.

**Implementation Notes**
- Integration: depends on a clean safety classification; should not run if any P0 check failed.
- Validation: `git status` should show renames, not deletes+adds, for moved files.
- Risks: a mid-batch failure requires explicit partial-state reporting.

### Content Repair

#### SelfReferenceUpdater

| Field | Detail |
|-------|--------|
| Intent | Keep same-folder `docs/specs/` self-references usable after the move. |
| Requirements | 2.2, 3.1, 3.2 |
| Owner / Reviewers | Implementation agent |

**Responsibilities & Constraints**
- For each moved folder `<name>`, replace only literal `docs/specs/<name>` occurrences inside files under `.kiro/specs/<name>/`.
- The match must be boundary-aware: `docs/specs/ASK-3` must not match inside `docs/specs/ASK-30` or `docs/specs/ASK-33`.
- Do not edit cross-spec references, historical narrative, missing-folder references, `spec.json` schema fields, or files outside the moved folder.

**Dependencies**
- Inbound: GitMoveExecutor — moved folder set (P0).
- Outbound: VerificationReporter — edited file set for sweep (P1).
- External: ripgrep/perl or equivalent bounded text replacement (P1).

**Contracts**: Service [ ] / API [ ] / Event [ ] / Batch [x] / State [ ]

##### Batch / Job Contract
- Trigger: after GitMoveExecutor completes for a folder or the full move batch.
- Input / validation: moved folder names; markdown files under each `.kiro/specs/<name>/`.
- Output / destination: updated markdown files with `.kiro/specs/<name>` self-references.
- Idempotency & recovery: replacement is idempotent for already-updated `.kiro/specs/<name>` text because the search literal is `docs/specs/<name>`; rerunning is safe.

**Implementation Notes**
- Integration: scoped per folder to prevent cross-key edits.
- Validation: post-edit sweep should show self-references updated and cross-spec `docs/specs/<other>` references still present.
- Risks: overly broad replacement could corrupt prefix-similar folder names; boundary check is mandatory.

### Verification and Reporting

#### VerificationReporter

| Field | Detail |
|-------|--------|
| Intent | Prove the migration is complete, safe, and explicitly report outcomes. |
| Requirements | 1.1, 2.1, 4.1, 4.2, 5.1, 5.2, 5.3 |
| Owner / Reviewers | Implementation agent |

**Responsibilities & Constraints**
- Run `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Sweep for `docs/specs` references and classify remaining hits as deferred live contract (`rename.md`), historical/spec-content mentions, or unexpected live dependencies.
- Provide `git log --follow` evidence for representative moved folders.
- Report moved, skipped, and deferred folder lists with reasons.

**Dependencies**
- Inbound: all prior stages (P0).
- Outbound: final implementation report (P0).
- External: unittest, ripgrep, Git (P0).

**Contracts**: Service [ ] / API [ ] / Event [ ] / Batch [ ] / State [x]

##### State Management
- State model: migration outcome state `{ moved[], skipped[], deferred[], verification{ unittest, referenceSweep, followEvidence } }`.
- Persistence & consistency: reported in the implementation result; no separate state file required.
- Concurrency strategy: n/a — single-threaded verification after mutation stages complete.

**Implementation Notes**
- Integration: final gate before claiming completion.
- Validation: any unexpected live `docs/specs/` dependency outside `rename.md` blocks completion.
- Risks: historical mentions may look like failures; classification must be explicit.

## Data Models

No structured application data changes. The migrated artifact is the directory tree itself: folder names are preserved exactly, and markdown file bytes are preserved except for approved self-referential replacements.

## Error Handling

### Error Strategy
Fail fast during the safety gate; stop and report partial state if mutation fails mid-batch; never silently continue with an unsafe or ambiguous folder.

### Error Categories and Responses
- **Destination collision**: skip/defer the folder and report `.kiro/specs/<folder>` already exists.
- **Unsafe content**: skip/defer the folder and report symlink/submodule/nested-repo/ignored-or-untracked content.
- **`git mv` failure**: stop the move batch, report folders already moved, and do not attempt reference updates for unmoved folders.
- **Replacement ambiguity**: if a self-reference pattern cannot be bounded safely, leave that file unchanged and report it.
- **Verification failure**: unittest failure or unexpected live `docs/specs/` dependency blocks completion; report exact evidence.

## Testing Strategy

### Unit Tests
- Existing repository suite: `python3 -m unittest discover -s tests -p 'test_*.py'` must pass; no new unit tests are required for a docs migration unless implementation introduces a reusable script.

### Integration Tests
- Filesystem/Git integration checks:
  - Every approved source folder is gone from `docs/specs/` and present at `.kiro/specs/<same-name>/`.
  - `git status`/`git diff --name-status` shows rename-style moves rather than delete+add where possible.
  - Boundary-aware replacement updates `docs/specs/ASK-3` but not `docs/specs/ASK-30`/`ASK-33`.

### E2E / Migration Verification
- `python3 -m unittest discover -s tests -p 'test_*.py'` passes.
- Repo-wide `docs/specs` sweep shows only deferred `rename.md` live contract plus historical/spec-content mentions.
- `git log --follow -- .kiro/specs/<representative-folder>/<file>` shows history for representative moved folders.
- Final report lists moved, skipped, and deferred folders.

## Migration Strategy

```mermaid
flowchart TB
  Phase1[Phase 1 Inventory and safety gate] --> Phase2[Phase 2 Git moves]
  Phase2 --> Phase3[Phase 3 Self reference updates]
  Phase3 --> Phase4[Phase 4 Verification and report]
  Phase4 -->|pass| Commit[Review and commit migration]
  Phase4 -->|fail| Stop[Stop and report partial state]
```

- **Phase 1 — Inventory/safety**: classify all folders; no mutations.
- **Phase 2 — Moves**: `git mv` approved folders; remove `docs/specs/` only if empty.
- **Phase 3 — Reference updates**: per-folder boundary-aware self-reference replacement.
- **Phase 4 — Verification/report**: unittest, sweeps, follow evidence, moved/skipped/deferred report.
- **Rollback triggers**: any P0 safety failure before mutation; any `git mv` failure; any verification failure before commit. Before commit, reverse moves/edits with Git; after commit, revert the migration commit rather than rewriting history.
- **Validation checkpoints**: safety plan reviewed before moves; `git status` inspected after moves; replacement sweep inspected before verification; unittest run last.
