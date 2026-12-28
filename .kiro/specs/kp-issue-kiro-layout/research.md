# Research & Design Decisions

---
**Purpose**: Capture discovery findings, architectural investigations, and rationale that inform the technical design.

## Summary
- **Feature**: `kp-issue-kiro-layout`
- **Discovery Scope**: Simple Addition (documentation-contract edit to two Markdown command files)
- **Key Findings**:
  - kiro-* skills hardcode `.kiro/specs/<feature>/` and `.kiro/steering/`: `kiro-spec-init` creates `.kiro/specs/[feature-name]/`, `kiro-discovery` writes `.kiro/specs/<feature>/brief.md` and `.kiro/steering/roadmap.md`, `kiro-template` resolves templates from the skill's own `templates/` root (project `docs/settings/templates/specs/` is a legacy copy, not consulted).
  - The repo's 20+ existing specs under `docs/specs/` were produced while `plan.md` pointed there; nothing in repo docs (`AGENTS.md`, `.github/copilot-instructions.md`, `docs/skill-dependencies.md`) mandates `docs/specs/` — the layout was driven entirely by the command file text being changed.
  - Only two live path references exist in scope: `plan.md:117` (step 5 item 4) and `start.md:81` (step 8 spec handoff). `rename.md` has ~10 `docs/specs/` references but was explicitly excluded by the user; it will fail to locate `.kiro/specs/` specs until a follow-up issue.
  - `tests/test_issue_skills.py` asserts contract structure (section gates via `md_section`, invocation strings, question-gate ordering) — no assertion pins the literal `docs/specs` path, so the edit is low-risk; the suite must still be run as Req 5.
  - The installed copy at `~/.agents/skills/kp-issue/` differs from the repo copy on unrelated Tern lines (installed is ahead); this spec edits only the repo files under `skills/kp-issue/commands/` in the worktree. Sync/install is handled by `skill-manager-cli`, not this change.

## Research Log

### kiro-* spec root location
- **Context**: Confirm the target layout the issue mandates is what kiro skills actually produce.
- **Sources Consulted**: `/Users/ansidev/.agents/skills/kiro-spec-init/SKILL.md`, `/Users/ansidev/.agents/skills/kiro-discovery/SKILL.md`, `/Users/ansidev/.agents/skills/kiro-template/SKILL.md`
- **Findings**: All spec writes go to `.kiro/specs/<feature>/`; steering to `.kiro/steering/`; templates resolve inside the kiro-template skill, never the project.
- **Implications**: plan.md must point discovery reads and verification at `.kiro/`; start.md must search `.kiro/specs/`.

### Legacy spec inventory
- **Context**: Size the opportunistic-migration rule and check for bulk-migration pressure.
- **Sources Consulted**: `docs/specs/*/spec.json` scan (23 spec dirs), `find . -name spec.json`
- **Findings**: 23 spec directories exist under `docs/specs/`; all completed except `skill-dependencies` (tasks unapproved). No `.kiro/` existed before this spec.
- **Implications**: Bulk migration is out of scope; the migration rule only fires when planning touches a legacy spec.

### Test contract surface
- **Context**: Assess breakage risk of editing command Markdown.
- **Sources Consulted**: `tests/test_issue_skills.py`, `tests/test_kp_issue_plan_zoxide.py`
- **Findings**: Tests extract Markdown sections and assert gate ordering/phrasing; path literals are not asserted.
- **Implications**: Edits must preserve section headings (`### 5.`, `### 6.`, `### 7.`) and numbered-item structure the tests slice on.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Inline path swap | Replace `docs/specs`/`docs/steering` literals, add migration sentence | Minimal diff, matches issue text | None material | Chosen |
| Centralize layout in one file | Single source-of-truth file both commands read | DRY | Adds indirection to a skill that is deliberately self-contained per command file | Rejected — skills vendor per-file instructions; no shared include mechanism exists |

## Design Decisions

### Decision: Where the migration rule lives
- **Context**: Req 4 needs a trigger point "when planning encounters a spec still under `docs/specs/`".
- **Alternatives Considered**:
  1. Step 5 item 4 (discovery output consumption) — migration happens as soon as the legacy location is known.
  2. Step 7 (pre-todo verification) — migration deferred until files are checked.
- **Selected Approach**: Step 5, alongside the discovery-file read. The legacy path is discovered there; moving it before spec generation keeps every downstream step (`.kiro`-only) uniform.
- **Rationale**: Earlier migration means `kiro-spec-init`/requirements/design/tasks never see a `docs/specs/` path; verification in step 7 can then require `.kiro/specs/` unconditionally.
- **Trade-offs**: A spec migrated in step 5 leaves `docs/specs/` even if planning later aborts — acceptable: `git mv` is reversible and the worktree is disposable.
- **Follow-up**: Implementer picks exact sentence placement; must use `git mv` inside the worktree and preserve the spec folder name.

### Decision: Step 7 verification wording
- **Context**: Req 2 requires verification to name `.kiro/specs/<feature>/` explicitly.
- **Selected Approach**: Amend the step 7 intro/bullets to require spec files under `.kiro/specs/<feature>/` (replacing the implicit "the spec" phrasing), keeping all existing approval-metadata checks unchanged.
- **Rationale**: Issue text mandates it; makes the verified location unambiguous for the agent.

## Risks & Mitigations
- `rename.md` still resolves spec folders under `docs/specs/` — mitigated by explicit out-of-scope decision; follow-up issue needed before renaming kiro-layout specs.
- Installed `~/.agents` copy diverges from repo on unrelated lines — mitigated by editing only repo files; `skill-manager-cli apply` syncs installs separately.
- Contract tests slice Markdown by section headings — mitigated by preserving `### N.` headings and numbered-list structure.

## References
- [kiro-spec-init SKILL.md](file:///Users/ansidev/.agents/skills/kiro-spec-init/SKILL.md) — `.kiro/specs/` creation
- [kiro-discovery SKILL.md](file:///Users/ansidev/.agents/skills/kiro-discovery/SKILL.md) — brief.md/roadmap.md paths
- Issue ASK-46 description — authoritative change list
