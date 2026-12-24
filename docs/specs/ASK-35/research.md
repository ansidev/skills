# Research & Design Decisions — ASK-35

## Summary

- **Feature**: Migrate `kp-issue-start` and `kp-issue-finish` workflows to
  `kp-issue start` and `kp-issue finish`.
- **Discovery Scope**: Extension (existing dispatcher and canonical command
  files staged by ASK-33; ASK-34 already migrated `new` and `plan`).
- **Key Findings**:
  - `skills/kp-issue/commands/start.md` and `finish.md` are byte-identical to
    `skills/kp-issue-start/SKILL.md` and `skills/kp-issue-finish/SKILL.md`
    minus frontmatter; only reference syntax and one adapter path need
    migration.
  - `finish.md` Rule 4 still names the pre-consolidation
    `skills/lib/host-runtime` path, while every workflow step already uses
    `<skill-directory>/lib/host-runtime`.
  - `.kp-issue-finish.json` is an existing repository settings filename that
    must not be renamed, so legacy-name absence checks must exempt it.
  - Sibling issues own the remaining work: ASK-36 migrates `rename`, ASK-37
    thins legacy skill dirs and removes their `lib/`/`scripts/`, ASK-38
    updates config, docs, and contract tests.

## Research Log

### Canonical command files vs legacy skills

- **Context**: Determine what remains for ASK-35 after ASK-33 and ASK-34.
- **Sources Consulted**: `diff -u` of `skills/kp-issue-{start,finish}/SKILL.md`
  against `skills/kp-issue/commands/{start,finish}.md`;
  `skills/kp-issue/SKILL.md`; commit `16032f3` (ASK-34).
- **Findings**: Bodies are identical except frontmatter. `start.md` has no
  explicit invocation line, launches with `'/skill:kp-issue-start <issue-key>'`,
  and refers to legacy sibling names `kp-issue-finish` and `kp-issue-plan`.
  `finish.md` documents `/kp-issue-finish ...`, Rule 4 names
  `skills/lib/host-runtime`, and the commit example names the `kp-issue-start`
  skill. The `.kp-issue-finish.json` settings filename appears in the
  Knowledge scope detection section.
- **Implications**: Edit the two command files in place; keep
  `.kp-issue-finish.json` unchanged and exempt it in legacy-name assertions.

### Test fixtures touching moved workflows

- **Context**: Identify tests that read or execute the migrated workflows.
- **Sources Consulted**: `tests/test_issue_skills.py`,
  `tests/test_host_runtime.py`, `tests/test_kp_issue_plan_zoxide.py`.
- **Findings**:
  - `test_issue_skills.py` start tests read
    `skills/kp-issue-start/SKILL.md` and execute `kp-issue-start` scripts and
    adapter; finish tests read `skills/kp-issue-finish/SKILL.md` and execute
    `kp-issue-finish` scripts. The finish workspace-close TUI test creates a
    worktree through `kp-issue-start` before exercising finish cleanup.
  - `test_host_runtime.py` uses `/kp-issue-start ASK-3` as an `agent-prompt`
    sample and keeps vendored-copy parity loops over legacy skill dirs.
  - `test_kp_issue_plan_zoxide.py` was already migrated by ASK-34.
- **Implications**: Update only the start/finish tests in
  `test_issue_skills.py` and the migrated-command prompt sample in
  `test_host_runtime.py`; leave legacy-layout assertions for ASK-37/38.

### Dispatcher binding and asset paths

- **Context**: Verify how migrated command files should reference bundled
  assets.
- **Sources Consulted**: `skills/kp-issue/SKILL.md` routing steps 1–3;
  `skills/kp-issue/lib/`.
- **Findings**: The dispatcher binds `<skill-directory>` to the directory
  containing `kp-issue/SKILL.md`, so `<skill-directory>/lib/host-runtime`
  resolves inside `skills/kp-issue/`. `lib/workspace-id-for-path.sh` is already
  present there; no command file references it directly.
- **Implications**: Replace `skills/lib/host-runtime` in `finish.md` Rule 4 with
  `<skill-directory>/lib/host-runtime`; tests verify the bundled files exist
  under `skills/kp-issue/`.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| A. In-place canonical migration | Edit staged `commands/start.md` and `commands/finish.md`; update named tests | Smallest diff, matches ASK-34 pattern and ASK-36/37/38 split | Legacy dirs still hold duplicate bodies until ASK-37 | Chosen |
| B. Delete legacy dirs now | Remove `skills/kp-issue-{start,finish}/` | Removes duplication sooner | Breaks legacy entrypoints and ASK-37 contract | Rejected |
| C. Keep legacy skills canonical | Point command files back at legacy skills | No rename work | Contradicts issue goal and ASK-33 self-contained layout | Rejected |

## Design Decisions

### Decision: In-place migration of canonical command files

- **Context**: Requirements 1.1–1.4 and 2.1–2.4.
- **Selected Approach**: Edit `commands/start.md` and `commands/finish.md` in
  place with unified invocation, launcher, and sibling-handoff strings; preserve
  all other instruction content.
- **Rationale**: ASK-33 already staged the canonical files; a content rename
  keeps behavior identical and leaves repository wiring to ASK-38.
- **Trade-offs**: Legacy skill directories keep their own copies until ASK-37,
  so tests that assert legacy-layout parity remain temporarily.
- **Follow-up**: ASK-37 thins legacy skills; ASK-38 updates docs and config.

### Decision: Exempt `.kp-issue-finish.json` from legacy-name checks

- **Context**: Requirement 2.1 and the settings filename contract.
- **Selected Approach**: Keep the `.kp-issue-finish.json` settings filename
  unchanged and scope legacy-name assertions to invocation/skill references
  (not the settings filename).
- **Rationale**: The settings filename is a user-facing repository contract;
  renaming it would change behavior and break the existing
  `.kp-issue-finish.json` test.
- **Trade-offs**: Legacy-name checks need a targeted pattern instead of a bare
  substring check.
- **Follow-up**: Tests assert the filename still exists and no legacy skill
  reference remains.

## Risks & Mitigations

- Incomplete rename leaves a legacy token in a command file — tests assert
  legacy-name and legacy-asset absence across both migrated files.
- Settings filename accidentally renamed — tests keep asserting
  `.kp-issue-finish.json` is present.
- Launcher string drift — tests assert `'/skill:kp-issue start <issue-key>'`
  and absence of `/skill:kp-issue-start`.
- Test scope creep into ASK-36/37/38 territory — only start/finish tests and the
  host-runtime prompt sample are edited.

## References

- `skills/kp-issue/SKILL.md` — dispatcher contract and `<skill-directory>`
  binding.
- `skills/kp-issue/commands/start.md`, `commands/finish.md` — migrated files.
- `docs/specs/ASK-33/`, `docs/specs/ASK-34/` — adjacent completed specs.
