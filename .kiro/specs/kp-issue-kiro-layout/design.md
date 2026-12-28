# Design Document

## Overview
This feature updates two `kp-issue` command instruction files — `skills/kp-issue/commands/plan.md` and `skills/kp-issue/commands/start.md` — so specification work uses the `.kiro` layout (`.kiro/specs/<feature>/`, `.kiro/steering/`) that the kiro-* skill family actually produces, adds an opportunistic migration rule for specs still under `docs/specs/`, and keeps the repository unittest suite passing. It is a documentation-contract change: no runtime code, no Kanpal or host-runtime behavior changes.

**Users**: Agents and operators running `/kp-issue plan` and `/kp-issue start`.
**Impact**: Planning reads discovery output from `.kiro/`, verifies specs under `.kiro/specs/`, migrates legacy `docs/specs/` specs on encounter, and start locates the approved spec under `.kiro/specs/`.

### Goals
- plan.md consumes `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md` (Req 1)
- plan.md step 7 verification requires spec files under `.kiro/specs/<feature>/` (Req 2)
- start.md step 8 locates the approved spec under `.kiro/specs/<feature>/` (Req 3)
- Opportunistic `git mv` migration of `docs/specs/` specs inside the worktree (Req 4)
- `python3 -m unittest discover -s tests` passes (Req 5)

### Non-Goals
- `rename.md` path updates (explicitly excluded; known follow-up gap)
- Bulk migration of the 23 existing `docs/specs/` folders
- Changes to kiro-* skills, host-runtime, Kanpal, or tests (unless a test pins the old path — none do)

## Boundary Commitments

### This Spec Owns
- Path references and verification rules inside `skills/kp-issue/commands/plan.md`
- The spec-location rule inside `skills/kp-issue/commands/start.md` step 8
- The opportunistic migration rule wording in plan.md

### Out of Boundary
- `skills/kp-issue/commands/rename.md` — still resolves spec folders under `docs/specs/`; will not find `.kiro/specs/` specs until a follow-up issue
- Historical `docs/specs/` folders not encountered during planning
- Installed copies under `~/.agents/skills/` (synced by `skill-manager-cli`, not this change)
- `tests/` — no edits expected; run only

### Allowed Dependencies
- kiro-discovery / kiro-spec-* layout contract (`.kiro/specs/<feature>/`, `.kiro/steering/`)
- Existing `tests/test_issue_skills.py` contract assertions (must keep passing; structure of headings/numbered items preserved)

### Revalidation Triggers
- kiro-* skills change their spec root again
- `rename.md` is updated to support `.kiro/specs/` (its `docs/specs/` scan should then cover both roots or migrate fully)
- Contract tests start asserting spec path literals

## Architecture

### Existing Architecture Analysis
The kp-issue skill is a set of self-contained Markdown command files; each file carries its own instructions with no shared includes. Path literals are inline. The only "architecture" is textual: section headings (`### N.`) and numbered items that `tests/test_issue_skills.py` slices via `md_section` and `gate()`.

### Architecture Pattern & Boundary Map
- Selected pattern: inline literal replacement + one added rule sentence. No new files, no indirection.
- Steering compliance: preserves the skill's self-contained per-command-file convention; does not introduce a shared layout file other commands would have to read.

### Technology Stack
| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Documentation | Markdown | Command instructions | plan.md, start.md |
| Verification | Python unittest | Contract tests | `python3 -m unittest discover -s tests` |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/plan.md`
  - Step 5 item 4: change `docs/specs/<feature>/brief.md` → `.kiro/specs/<feature>/brief.md` and `docs/steering/roadmap.md` → `.kiro/steering/roadmap.md`.
  - Step 5: add the opportunistic migration rule — when the issue's spec is found under `docs/specs/`, `git mv` it to `.kiro/specs/` inside the issue worktree before use (preserve folder name; stop and report on failure rather than continuing with the legacy path).
  - Step 7: require spec files (`spec.json`, `requirements.md`, `design.md`, `tasks.md`, `brief.md`) under `.kiro/specs/<feature>/` explicitly; keep all approval-metadata bullets unchanged.
- `skills/kp-issue/commands/start.md`
  - Step 8 "Specification handoff": change `docs/specs/<feature>/` → `.kiro/specs/<feature>/`; keep the unambiguous-match and stop-and-ask behavior verbatim.

### Unchanged
- `skills/kp-issue/commands/rename.md`, `new.md`, `finish.md`, `SKILL.md`
- `tests/` — verified by running, not edited (no path-literal assertions exist)

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1 | plan.md reads `.kiro` discovery output | plan.md step 5 item 4 | Markdown instruction text | n/a |
| 2 | plan.md step 7 verifies `.kiro/specs/` | plan.md step 7 | Markdown instruction text | n/a |
| 3 | start.md handoff under `.kiro/specs/` | start.md step 8 | Markdown instruction text | n/a |
| 4 | Opportunistic `git mv` migration | plan.md step 5 | Markdown instruction text | n/a |
| 5 | Unittest suite passes | tests/ (read-only) | `python3 -m unittest discover -s tests` | n/a |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies | Contracts |
|-----------|--------------|--------|--------------|------------------|-----------|
| plan.md | skill instructions | Planning workflow spec paths + migration rule | 1, 2, 4 | kiro-discovery output layout | Markdown text contract |
| start.md | skill instructions | Implementation spec handoff path | 3 | plan.md-produced spec.json | Markdown text contract |
| test suite | verification | Contract regression check | 5 | tests/test_issue_skills.py | unittest |

No new boundaries, services, or APIs are introduced; per-component detail blocks are omitted as non-applicable.

## Error Handling

### Error Strategy
Instruction-file change; the only runtime-relevant failure mode is a contract-test regression, caught by running the suite.

### Error Categories and Responses
- **Migration failure** (Req 4 edge): plan.md instructs `git mv` inside the worktree; on failure the planning agent stops and reports rather than silently using the legacy path — consistent with the workflow's existing stop-on-error posture.
- **Ambiguous spec match** (Req 3): unchanged — start.md already stops and asks when zero or multiple `.kiro/specs/` candidates match.

## Testing Strategy

### Unit Tests
- Existing: `tests/test_issue_skills.py` contract assertions on plan.md/start.md section structure and question gates — must still pass unchanged (Req 5).

### Integration Tests
- n/a — no executable code changes.

### Verification
- `python3 -m unittest discover -s tests` in the issue worktree after edits (the issue's named check).
- Manual grep evidence: no remaining `docs/specs`/`docs/steering` references in `plan.md`/`start.md` outside the migration-rule wording that names the legacy path.
