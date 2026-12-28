# Research & Design Decisions

---
**Purpose**: Capture discovery findings, architectural investigations, and rationale that inform the technical design.

## Summary
- **Feature**: `legacy-specs-kiro-migration`
- **Discovery Scope**: Extension / repository maintenance migration
- **Key Findings**:
  - `docs/specs/` contains 28 tracked folders: 15 kiro-era folders with `spec.json` and 13 older folders with only `requirements.md`, `design.md`, and `tasks.md`.
  - `.kiro/specs/` currently contains only `kp-issue-kiro-layout/`; there are no destination name collisions.
  - No `docs/steering/` or `.kiro/steering/` exists, so no steering files move.
  - The only live non-spec `docs/specs/` contract found is `skills/kp-issue/commands/rename.md`; it is explicitly deferred.
  - Legacy spec docs contain 101 `docs/specs/<folder>` mentions: 38 self-references, 61 cross-spec references, and 2 references to missing folders.

## Research Log

### Legacy spec inventory
- **Context**: Determine whether "spec folders" means all 28 directories or only kiro-era folders with `spec.json`.
- **Sources Consulted**: `find docs/specs -mindepth 1 -maxdepth 1 -type d`, per-folder file listing, `spec.json` approval metadata scan.
- **Findings**:
  - 28 folders total.
  - 15 folders have `spec.json`; 13 older folders have only `requirements.md`, `design.md`, and `tasks.md`.
  - `skill-dependencies` has `approvals.tasks.approved: false`; all other `spec.json` folders have requirements/design/tasks generated and approved.
  - `knowledge-recording-improvements` has `spec.json` but lacks `brief.md` and `research.md`.
- **Implications**: Moving all 28 folders preserves the complete historical tree; folders without `spec.json` remain archives and do not become valid kiro specs unless separately backfilled.

### Live path contracts
- **Context**: Identify repo mechanisms that depend on `docs/specs/` continuing to exist.
- **Sources Consulted**: `rg -l 'docs/specs|docs/steering'`, `skills/kp-issue/commands/{plan,start,rename}.md`, `tests/`, `config.yaml`, hooks, repo docs.
- **Findings**:
  - `skills/kp-issue/commands/plan.md` already targets `.kiro/specs/` and keeps an opportunistic `docs/specs/` migration rule that degrades gracefully when `docs/specs/` is absent.
  - `skills/kp-issue/commands/start.md` already targets `.kiro/specs/<feature>/`.
  - `skills/kp-issue/commands/rename.md` still resolves and propagates specs under `docs/specs/`; after migration it will find no specs there. This gap was explicitly deferred by `kp-issue-kiro-layout`.
  - `tests/` has no `docs/specs` or `.kiro/specs` assertions; hooks/config/docs have no live `docs/specs` dependency.
- **Implications**: The migration is mechanically safe; the only live contract casualty is the already-deferred `rename.md` gap, which becomes active for all specs.

### Reference update surface
- **Context**: Size the approved narrow self-referential path update.
- **Sources Consulted**: Python scan of `docs/specs/**/*.md` for literal `docs/specs/<folder>` tokens, classified by containing folder and target existence.
- **Findings**:
  - 38 self-references across folders such as `ASK-10`, `ASK-15`, `ASK-28`–`ASK-37`, `skill-dependencies`, and `wt-github-pr`.
  - 61 references point to other existing spec folders and must remain unchanged per approved scope.
  - 2 references point to missing folders (`ASK-38`, `retired-spec-dependency-cleanup`) and must remain unchanged.
  - Folder names have prefix collisions (`ASK-3` vs `ASK-30`/`ASK-33`), so replacement must be boundary-aware.
- **Implications**: The updater must replace `docs/specs/<exact-folder>` only inside that folder's moved files and must not match longer folder names.

### Git move constraints
- **Context**: Verify `git mv` can preserve history without collisions or unsafe content.
- **Sources Consulted**: `git status`, `git ls-files`, `git worktree list`, `.gitignore`, symlink/submodule/nested-repo scan.
- **Findings**:
  - Working tree is clean; all 28 folders are tracked regular files/directories.
  - No symlinks, submodules, nested `.git` directories, or untracked/ignored content inside `docs/specs/`.
  - `.gitignore` does not exclude `.kiro/` or `docs/specs/`.
  - `.kiro/specs/` has no name collisions with the 28 source folders.
- **Implications**: Per-folder `git mv docs/specs/<folder> .kiro/specs/<folder>` is viable; implementation should still pre-check destination absence and folder safety.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Procedural migration in tasks | Run inventory checks, `git mv`, bounded self-reference replacement, and verification commands during implementation | No new committed abstraction; matches one-time migration; easy review via diff | Relies on careful command execution | Selected |
| Committed migration script | Add a reusable script under `scripts/` or `skills/` | Repeatable for future legacy trees | Adds permanent code for a one-time migration; more review surface | Rejected |
| Partial migration | Move only `spec.json`-backed folders | Keeps `.kiro/specs/` uniformly kiro-valid | Leaves `docs/specs/` populated; violates approved all-folder direction | Rejected |

## Design Decisions

### Decision: Move all 28 folders with `git mv`
- **Context**: Requirements approved bulk-preserve migration of every safely movable `docs/specs/*` folder.
- **Alternatives Considered**:
  1. Move only folders with `spec.json`.
  2. Move all folders but normalize metadata during the move.
- **Selected Approach**: Move all 28 folders with per-folder `git mv`, preserving bytes and history; do not normalize `spec.json` or backfill missing metadata.
- **Rationale**: The approved direction is bulk-preserve; metadata normalization and missing-file backfill are explicitly out of scope.
- **Trade-offs**: `.kiro/specs/` will contain pre-`spec.json` archives; kiro tooling already tolerates folders without `spec.json` because lookups key off `spec.json`.
- **Follow-up**: Verify no kiro command enumerates `.kiro/specs/*` requiring `spec.json` during implementation verification.

### Decision: Update only self-referential path literals
- **Context**: Requirements limit reference updates to `docs/specs/<same-folder>` inside that folder's moved docs.
- **Alternatives Considered**:
  1. Rewrite every `docs/specs/*` reference to `.kiro/specs/*`.
  2. Leave all references untouched.
- **Selected Approach**: For each moved folder `<name>`, replace boundary-aware literal `docs/specs/<name>` with `.kiro/specs/<name>` only in files under `.kiro/specs/<name>/`.
- **Rationale**: This keeps self-references usable while preserving historical narrative and cross-spec references exactly as approved.
- **Trade-offs**: Cross-spec references to moved folders become stale `docs/specs/` paths; this is an accepted consequence of the approved narrow scope.
- **Follow-up**: Use a boundary-aware pattern so `ASK-3` does not match inside `ASK-30`/`ASK-33`.

### Decision: Defer `rename.md` and schema cleanup
- **Context**: `rename.md` still points at `docs/specs/`; `spec.json` schema drift exists (`name` vs `feature_name`).
- **Alternatives Considered**:
  1. Update `rename.md` to `.kiro/specs/` in this spec.
  2. Normalize `spec.json` fields while moving.
- **Selected Approach**: Leave both unchanged; document `rename.md` as an active known gap after migration.
- **Rationale**: Both were explicit non-goals in requirements and prior `kp-issue-kiro-layout` scope.
- **Trade-offs**: `kp-issue rename` cannot locate migrated specs until a follow-up issue updates `rename.md`.
- **Follow-up**: File or link a follow-up issue for `rename.md` `.kiro/specs/` support if one does not already exist.

### Decision: Procedural execution, no committed script
- **Context**: This is a one-time repository migration.
- **Alternatives Considered**:
  1. Add a permanent migration script.
  2. Execute bounded shell/perl commands during implementation tasks.
- **Selected Approach**: Execute the migration procedurally in the issue worktree and verify with repo checks; do not commit a migration script.
- **Rationale**: Simplification lens: the smallest design that satisfies requirements is a documented procedure plus verification, not permanent tooling.
- **Trade-offs**: Implementation must be careful and repeatable; tasks must spell out exact checks.
- **Follow-up**: If the migration reveals recurring need, a later issue can add tooling.

## Risks & Mitigations
- Risk: Cross-spec references become stale after all folders move — Mitigation: explicitly approved scope; verification sweep distinguishes historical mentions from live contracts.
- Risk: `rename.md` becomes actively unable to find specs — Mitigation: deferred by requirements; call out in final report and recommend follow-up.
- Risk: Prefix collision during self-reference replacement (`ASK-3` vs `ASK-30`) — Mitigation: boundary-aware literal replacement scoped to each moved folder.
- Risk: A folder is unsafe to move — Mitigation: pre-check tracked status, symlinks, submodules, nested repos, ignored/untracked content, and destination absence; skip/defer with reason.
- Risk: Empty `docs/specs/` parent remains — Mitigation: after all non-deferred folders move, remove `docs/specs/` only if empty; otherwise leave it for deferred folders.

## References
- `.kiro/specs/kp-issue-kiro-layout/brief.md` — prior spec that established `.kiro/specs/` and deferred bulk migration plus `rename.md`.
- `skills/kp-issue/commands/plan.md` — current plan workflow targets `.kiro/specs/` and retains opportunistic `docs/specs/` migration.
- `skills/kp-issue/commands/start.md` — approved-spec lookup under `.kiro/specs/<feature>/`.
- `skills/kp-issue/commands/rename.md` — deferred live contract still bound to `docs/specs/`.
- `AGENTS.md` — repository verification command `python3 -m unittest discover -s tests -p 'test_*.py'`.
