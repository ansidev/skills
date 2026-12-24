# Design Document — ASK-33

## Overview

Introduce `skills/kp-issue/SKILL.md` as the single dispatch entrypoint for the
kp-issue skill family (`new`, `plan`, `start`, `finish`, `rename`) and move
every shared host-runtime asset and script under `skills/kp-issue/{lib,scripts}`,
eliminating the duplicated per-skill copies and the obsolete `skills/lib/`.

**Purpose**: one entrypoint, one copy of host-runtime code.
**Users**: operators invoking `/kp-issue <command> <inputs>`; maintainers
keeping the adapter and scripts in sync.
**Impact**: removes 17 duplicated files across five skill directories, rewrites
path references in kept skill instructions, docs, and tests, registers the new
skill in `config.yaml`.

### Goals
- Missing/unknown commands fail with the command list and zero side effects.
- Host-runtime adapter and `zx-import.sh` exist in exactly one location.
- Kept skills and docs point at the consolidated paths; the test suite is green.

### Non-Goals
- Deleting or rewriting `skills/kp-issue-<command>/` skill directories.
- Changing host-runtime adapter operations or subcommand workflow semantics.
- Splitting or renaming existing specs.

## Boundary Commitments

### This Spec Owns
- The `skills/kp-issue/SKILL.md` dispatch contract.
- The single `skills/kp-issue/lib/` and `skills/kp-issue/scripts/` asset
  locations and deletion of their duplicates.
- Path reference migration in kept `kp-issue-<command>/SKILL.md` files,
  `AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`, and
  `config.yaml`, plus test fixture migration.

### Out of Boundary
- Removing the legacy `kp-issue-<command>` skill directories.
- Adapter internals (`host-runtime.sh` logic) and subcommand rules.
- Installing skills into agent directories (`skill-manager-cli apply` runtime).

### Allowed Dependencies
- Agent-directed skill delegation: there is no programmatic skill-loader API;
  a skill hands off by instructing the agent to read and follow a sibling
  `SKILL.md` at `<skill-directory>/../kp-issue-<command>/SKILL.md`, binding
  `<skill-directory>` to that sibling's directory (same convention as
  `kp-issue-new` invoking `kp-issue-plan` and `kp-issue-plan` loading
  `kiro-discovery`).
- Existing `skills/kp-issue-<command>/SKILL.md` remain canonical instruction
  sets (read-only dependency).
- Existing test conventions (`python3 -m unittest discover -s tests`).

### Revalidation Triggers
- Changing the shared asset path (`skills/kp-issue/lib` or `scripts`).
- Changing which subcommands exist or the wrapper op allow-list.
- Removing a legacy `kp-issue-<command>` skill directory.

## Architecture

### Existing Architecture Analysis
Each `kp-issue-*` skill is self-contained today: it carries `lib/host-runtime*`
and `scripts/script.sh`, and `kp-issue-plan` carries `scripts/zx-import.sh`.
`skills/lib/` holds a further shared copy. Instructions invoke
`bash <skill-directory>/lib/host-runtime ...`.

### Architecture Pattern & Boundary Map
Dispatcher + single shared asset bundle. `kp-issue` owns the shared
`lib/`/`scripts/`; sibling skills reference them with a sibling-relative path.

```mermaid
graph LR
    Operator --> KpIssue[kp-issue skill]
    KpIssue --> CmdSkill[kp-issue-command SKILL.md]
    CmdSkill --> SharedLib[skills kp-issue lib]
    CmdSkill --> SharedScripts[skills kp-issue scripts]
    SharedLib --> Host[Host adapter boundary]
```

**Architecture Integration**:
- Selected pattern: thin dispatcher + shared asset bundle.
- Domain boundaries: dispatch contract vs canonical workflows vs runtime assets.
- Existing patterns preserved: skill Markdown + vendored shell adapter envelope.
- New components rationale: only `kp-issue` skill and shared dirs are new.
- Steering compliance: skill self-contained convention updated in `AGENTS.md`.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| CLI/Markdown | Agent skill SKILL.md | Dispatch and workflow instructions | YAML frontmatter preserved |
| Scripts | Bash 3.2-compatible | Wrapper and adapter entrypoints | No new dependencies |
| Tests | Python `unittest` | Path uniqueness and suite checks | Existing harness |

## File Structure Plan

### Directory Structure
```
skills/kp-issue/
├── SKILL.md                 # NEW: dispatch contract for new|plan|start|finish|rename
├── lib/
│   ├── host-runtime         # MOVED from skills/lib/host-runtime
│   ├── host-runtime.sh      # MOVED from skills/lib/host-runtime.sh
│   └── workspace-id-for-path.sh  # MOVED from kp-issue-finish/lib/
└── scripts/
    ├── script.sh            # NEW consolidated wrapper (union allow-list)
    └── zx-import.sh         # MOVED from kp-issue-plan/scripts/
```

### Modified Files
- `skills/kp-issue-{new,plan,start,finish,rename}/SKILL.md` — replace
  `<skill-directory>/lib/...` and `<skill-directory>/scripts/...` references
  with `<skill-directory>/../kp-issue/lib/...` /
  `<skill-directory>/../kp-issue/scripts/...`.
- `skills/lib/`, `skills/kp-issue-*/lib/host-runtime*`,
  `skills/kp-issue-*/scripts/script.sh`,
  `skills/kp-issue-plan/scripts/zx-import.sh` — deleted duplicates.
- `config.yaml` — add `kp-issue` entry (`state: installed`).
- `AGENTS.md` — update layout bullet to single shared location.
- `docs/host-runtime.md` — point adapter path at `skills/kp-issue/lib/...`.
- `docs/skill-dependencies.md` — update vendor copy wording, wrapper paths,
  co-install note, inventory count.
- `tests/test_host_runtime.py` — `CLI` to shared path; replace vendored parity
  test with existence + uniqueness assertions.
- `tests/test_issue_skills.py` — `run_script`/`runtime_result` point at shared
  wrapper/adapter; rename assertions updated to shared files; rejection message
  updated to `../lib/host-runtime`.
- `tests/test_kp_issue_plan_zoxide.py` — `SCRIPT` to
  `skills/kp-issue/scripts/zx-import.sh`.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1–1.2 | Parse command/inputs; supported set | KpIssueSkill | Dispatch contract | Command dispatch |
| 1.3–1.4 | Missing/unknown command listing | KpIssueSkill | Dispatch contract | Command dispatch |
| 1.5 | Valid frontmatter | KpIssueSkill | Frontmatter | — |
| 2.1–2.2 | One canonical instruction set, no duplication | KpIssueSkill | Path resolution | Command dispatch |
| 2.3 | Legacy dirs present and invokable | Modified SKILL.md | Sibling-relative path | — |
| 3.1–3.4 | Single lib/scripts locations, deletions | SharedRuntimeBundle | File layout | — |
| 3.5 | Union wrapper ops | SharedScripts | Wrapper allow-list | — |
| 4.1–4.4 | Reference integrity, docs, config, no stale refs | ReferenceMigration | Path convention | — |
| 5.1–5.3 | Test fixture migration, suite green, uniqueness | TestSuite | unittest | Verification |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| KpIssueSkill | Skill dispatch | Route `/kp-issue` to canonical instruction | 1.1–1.5, 2.1–2.2 | Existing skill dirs (P0), agent read-and-follow convention (P0) | Service (contract) |
| SharedRuntimeBundle | Runtime assets | Own one `lib/` and `scripts/` copy | 3.1–3.5 | host-runtime.sh (P0), zoxide (P1) | State (file layout) |
| ReferenceMigration | Docs/config | Point consumers at shared paths | 2.3, 4.1–4.4 | KpIssueSkill (P1), SharedRuntimeBundle (P0) | — |
| TestSuite | Verification | Guard layout and suite green | 5.1–5.3 | SharedRuntimeBundle (P0) | Service (tests) |

### Skill Dispatch

#### KpIssueSkill

| Field | Detail |
|-------|--------|
| Intent | Parse `/kp-issue <command> <inputs>` and route or reject |
| Requirements | 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2 |

**Responsibilities & Constraints**
- First positional token = command; remaining tokens forwarded verbatim.
- Supported set is exactly `new`, `plan`, `start`, `finish`, `rename`.
- Missing or unknown command reports the supported list and stops before
  reading any workflow file or taking any Kanpal, git, or host action.
- Success resolves the command to the sibling file
  `<skill-directory>/../kp-issue-<command>/SKILL.md`; the agent reads and
  follows that file as the canonical instruction set for this invocation,
  binding `<skill-directory>` to that sibling skill's directory and treating
  the remaining tokens as that workflow's positional inputs. No instruction
  text is copied into `skills/kp-issue/`.

**Contracts**: Service [x]

##### Service Interface
```
Input:  argv = [command?, ...inputs]
Output:
  - supported command -> agent reads and follows
    <skill-directory>/../kp-issue-<command>/SKILL.md with <skill-directory>
    bound to the sibling dir and remaining tokens as positional inputs
  - missing/unknown    -> error message listing new, plan, start, finish, rename,
    reported before any file read or action
Preconditions: command token is the first positional token.
Postconditions: no file reads or side effects on rejection; inputs unchanged and
directory context rebound on routing.
Invariants: exactly one canonical instruction set per supported command.
```

**Implementation Notes**
- Integration: frontmatter `name: kp-issue`; description states the subcommands;
  handoff uses the repo's existing "load and follow" / "invoke skill"
  agent-directed convention, not a programmatic loader.
- Validation: rejection branches listed before any routing step; contract test
  asserts each mapped target file exists with its original frontmatter, the
  `<skill-directory>` rebinding and token-forwarding rule are stated, and the
  check documents that Markdown inspection is static (runtime behavior is
  agent-executed, verified by a manual smoke of `/kp-issue <command>`).
- Risks: installed without sibling skill dirs — mitigated by co-install docs;
  agent skips the handoff — mitigated by an explicit "read and follow" step and
  stop conditions.

### Runtime Assets

#### SharedRuntimeBundle

| Field | Detail |
|-------|--------|
| Intent | Single location for adapter, helpers, wrapper, zx-import |
| Requirements | 3.1, 3.2, 3.3, 3.4, 3.5 |

**Responsibilities & Constraints**
- `skills/kp-issue/lib/` holds `host-runtime`, `host-runtime.sh`,
  `workspace-id-for-path.sh`.
- `skills/kp-issue/scripts/` holds `script.sh`, `zx-import.sh`.
- `script.sh` sources `../lib/host-runtime.sh` and accepts the 11-op union:
  `detect`, `worktree-create`, `worktree-lookup`, `worktree-remove`,
  `worktree-rename`, `agent-start`, `agent-prompt`, `workspace-get`,
  `workspace-lookup`, `workspace-rename`, `workspace-close`.
- Unknown op returns `INVALID_ARGS` message naming `../lib/host-runtime` and
  the supported ops.
- No files remain under `skills/lib/` or `skills/kp-issue-*/{lib,scripts}/`.

**Implementation Notes**
- Integration: adapter content is moved byte-identically (MD5 verified).
- Validation: `bash -n` on each script; wrapper op coverage test.
- Risks: stale references — grep test enforces absence.

### Reference Migration and Tests

#### ReferenceMigration
- Path convention: sibling skills use
  `<skill-directory>/../kp-issue/lib/...` and `.../scripts/...`; `kp-issue`
  itself uses `<skill-directory>/lib/...` and `.../scripts/...`.
- `config.yaml`: add `kp-issue` with `state: installed`.
- `AGENTS.md`: replace vendoring bullet with single shared location.
- `docs/host-runtime.md`: replace `skills/lib/host-runtime.sh` references.
- `docs/skill-dependencies.md`: replace "vendored" wording with shared
  `skills/kp-issue/lib` pointer across legend, matrix cells, shared-binaries,
  per-skill sections, and troubleshooting; add `kp-issue` inventory row/heading;
  update inventory counts 15 → 16 local skills and 11 → 12 installed, and drop
  the `plus lib/` clause; note the co-install dependency.

#### TestSuite
- `test_host_runtime.py`: `CLI` -> `skills/kp-issue/lib/host-runtime`; adapter
  tuple -> single path; parity test becomes "single canonical adapter exists;
  no copies in `skills/lib` or `kp-issue-*/lib`"; wrapper test uses shared
  `script.sh`.
- `test_issue_skills.py`: helpers resolve shared wrapper/adapter; rename
  assertions target shared files; rejection message expectation updated.
- `test_kp_issue_plan_zoxide.py`: `SCRIPT` -> shared `zx-import.sh`.
- New assertions: `skills/kp-issue/SKILL.md` exists with frontmatter;
  `zx-import.sh` absent from `kp-issue-plan/scripts`; no references to removed
  paths in kept skills/docs.

## Error Handling

### Error Categories and Responses
- **User error — missing/unknown command**: print supported command list, stop,
  no side effects (1.3, 1.4).
- **User error — unknown wrapper op**: `INVALID_ARGS` envelope listing
  supported ops (3.5).
- **System error — missing shared adapter**: existing stop conditions in kept
  skills remain unchanged; path now resolves to `../kp-issue/lib/host-runtime`.

## Testing Strategy

- Unit: wrapper accepts all 11 union ops; rejects unknown op with updated
  message; `zx-import.sh` found at shared location.
- Integration: `test_host_runtime.py` CLI contract against shared adapter;
  `test_issue_skills.py` skill flow tests through shared wrapper/adapter.
- Uniqueness: assertions that no adapter/zx-import copies exist under
  `skills/lib/` or `skills/kp-issue-*/{lib,scripts}/`.
- Content: grep-based test that kept skill/docs files contain no removed-path
  references (including relative forms like `<skill-directory>/lib/host-runtime`
  and `<skill-directory>/scripts/zx-import.sh`) and all adapter invocations use
  the shared path.
- Dispatcher contract: static assertions that each of the five commands maps to
  an existing sibling `SKILL.md` with preserved frontmatter and that rejection
  branches list the commands and stop before any action; runtime handoff is
  agent-executed and checked by a manual `/kp-issue <command>` smoke.
- Suite: `python3 -m unittest discover -s tests -p 'test_*.py'` passes.

## Migration Strategy

Move files first (single shared location), update references, delete duplicates,
then run it:
- Validation checkpoints: `bash -n` on moved scripts; `python3 -m unittest
  discover -s tests -p 'test_*.py'`; `skill-manager-cli apply --dry-run`.
- Rollback: revert the consolidation commit; no external state changes.

## Revision (2026-12-24)

Implemented architecture supersedes earlier sibling-delegation wording:

- `skills/kp-issue/SKILL.md` routes each command to
  `<skill-directory>/commands/<command>.md`; it never mentions sibling
  `kp-issue-*/SKILL.md` files.
- `skills/kp-issue/commands/{new,plan,start,finish,rename}.md` hold duplicated
  copies of the legacy workflow bodies; `<skill-directory>` stays bound to the
  `kp-issue` skill directory so bundled `lib/` and `scripts/` resolve there.
- Legacy `kp-issue-*` skills and `skills/lib/` are left untouched; the branch
  only adds `skills/kp-issue/` (lib, scripts, commands), registers `kp-issue` in
  `config.yaml`, adds its inventory row/heading in `docs/skill-dependencies.md`
  (16 skills / 12 installed), and adds `kp-issue` tests.
