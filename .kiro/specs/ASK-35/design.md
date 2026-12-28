# Design Document — ASK-35

## Overview

Migrate the `start` and `finish` workflows from the legacy `kp-issue-start` /
`kp-issue-finish` invocation names to the canonical
`skills/kp-issue/commands/` instruction files already staged by ASK-33. The
change is an in-place content migration of two Markdown command files plus
their behavioral tests; it adds no new runtime, adapter, or configuration
behavior.

**Purpose**: `/kp-issue start` and `/kp-issue finish` must instruct the agent
with unified syntax and bundled `kp-issue` asset paths instead of legacy
entrypoints and pre-consolidation adapter paths.
**Users**: operators invoking `/kp-issue start <issue-key>` and
`/kp-issue finish --issue <issue-key> --base <base-branch> [--cancel] [-y]`;
maintainers running the test suite.
**Impact**: edits `skills/kp-issue/commands/start.md`,
`skills/kp-issue/commands/finish.md`, `tests/test_issue_skills.py`, and
`tests/test_host_runtime.py`.

### Goals

- Both canonical command files use only unified invocation, launch, and
  sibling-handoff syntax.
- Both canonical command files reference the `kp-issue` bundled adapter via
  the dispatcher's `<skill-directory>` binding; `finish.md` no longer names
  `skills/lib/host-runtime`.
- Behavioral tests read the migrated command files and execute `kp-issue`
  assets; the full suite stays green.

### Non-Goals

- Editing or removing legacy `skills/kp-issue-{start,finish}/` directories.
- Migrating `rename` (`commands/rename.md`).
- Updating `config.yaml`, `AGENTS.md`, docs, or dependency inventories.
- Changing dispatcher behavior, adapter internals, settings filenames, or
  workflow semantics.

## Boundary Commitments

### This Spec Owns

- Canonical Markdown instructions in `skills/kp-issue/commands/start.md` and
  `skills/kp-issue/commands/finish.md`.
- Start/finish contract assertions and adapter/script tests in
  `tests/test_issue_skills.py`, plus the migrated-command invocation sample in
  `tests/test_host_runtime.py`.
- Spec records under `.kiro/specs/ASK-35/`.

### Out of Boundary

- Legacy skill directories, their `SKILL.md` bodies, `lib/`, and `scripts/`
  (ASK-37).
- `skills/kp-issue/commands/rename.md` (ASK-36).
- Repository wiring, config, active docs, and inventory parity tests (ASK-38).
- `skills/kp-issue/SKILL.md`, `skills/kp-issue/lib/`, and
  `skills/kp-issue/scripts/` implementation.

### Allowed Dependencies

- The ASK-33 dispatcher contract: `<skill-directory>` is bound to the
  `kp-issue` skill directory before `commands/<command>.md` is loaded, and
  remaining tokens are forwarded unchanged as positional inputs.
- The existing bundled assets at `skills/kp-issue/lib/host-runtime`,
  `skills/kp-issue/lib/workspace-id-for-path.sh`, and
  `skills/kp-issue/scripts/script.sh` (read-only).
- The existing Python `unittest` harness and helper methods in
  `tests/test_issue_skills.py` and `tests/test_host_runtime.py`.

### Revalidation Triggers

- Changing the dispatcher's `<skill-directory>` binding or command table.
- Moving `lib/host-runtime`, `scripts/script.sh`, or `commands/*.md`.
- Removing or thinning legacy `kp-issue-{start,finish}` directories in ASK-37.
- Renaming the `kp-issue start` / `kp-issue finish` invocation syntax or the
  `.kp-issue-finish.json` settings filename.

## Architecture

### Existing Architecture Analysis

`skills/kp-issue/SKILL.md` maps `start` and `finish` to
`<skill-directory>/commands/start.md` and `commands/finish.md`, binds
`<skill-directory>` to the `kp-issue` skill directory, and forwards remaining
tokens as inputs. ASK-33 copied the legacy instruction bodies into those files
verbatim (minus frontmatter), so they still name legacy skills and, in
`finish.md` Rule 4, the old shared adapter path.

### Architecture Pattern & Boundary Map

No structural change: the migration edits the two canonical Markdown leaves and
the tests that read them. The dispatcher and bundled assets remain unchanged.

```mermaid
graph LR
    Operator --> Dispatcher[kp-issue dispatcher]
    Dispatcher --> StartCmd[commands start.md]
    Dispatcher --> FinishCmd[commands finish.md]
    StartCmd --> FinishCmd
    StartCmd --> Adapter[kp-issue lib host-runtime]
    FinishCmd --> Adapter
    FinishCmd --> WorkspaceId[kp-issue lib workspace-id-for-path.sh]
```

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Instructions | Markdown agent command files | Canonical `start` / `finish` workflows | Existing style and structure preserved |
| Tests | Python `unittest` | Contract and behavior verification | Existing harness |

## File Structure Plan

### Modified Files

- `skills/kp-issue/commands/start.md` — canonical `start` instructions; retitle
  to `# kp-issue start`, add an explicit `Invocation: /kp-issue start
  <issue-key>` line, rename launcher arguments and sibling references, keep
  `<skill-directory>/lib/host-runtime`.
- `skills/kp-issue/commands/finish.md` — canonical `finish` instructions;
  retitle to `# kp-issue finish`, update the invocation line, replace Rule 4's
  `skills/lib/host-runtime` with `<skill-directory>/lib/host-runtime`, rename
  the sibling reference in the commit example, keep `.kp-issue-finish.json`.
- `tests/test_issue_skills.py` — start/finish tests read
  `skills/kp-issue/commands/{start,finish}.md`; adapter/script tests use the
  `kp-issue` adapter and script; assertions verify unified syntax and no legacy
  names/paths.
- `tests/test_host_runtime.py` — migrated-command prompt sample becomes
  `/kp-issue start ASK-3`.

### New Files

- `.kiro/specs/ASK-35/brief.md`, `requirements.md`, `design.md`, `research.md`,
  `tasks.md`, `spec.json` — this specification.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Canonical `start` instructions and invocation | StartCommandInstructions | Markdown contract | `/kp-issue start` dispatch |
| 1.2 | Canonical `finish` instructions and invocation | FinishCommandInstructions | Markdown contract | `/kp-issue finish` dispatch |
| 1.3 | Preserve `start` rules, gates, handoff, transitions | StartCommandInstructions | Markdown contract | Start workflow |
| 1.4 | Preserve `finish` rules, checklist, cancel, merge, knowledge | FinishCommandInstructions | Markdown contract | Finish workflows |
| 2.1 | No legacy names except `.kp-issue-finish.json` | StartCommandInstructions, FinishCommandInstructions | Markdown contract | — |
| 2.2 | `start` launcher uses `/skill:kp-issue start` | StartCommandInstructions | Launch arguments | TUI/desktop launch |
| 2.3 | `start` sibling refs use `kp-issue finish` / `kp-issue plan` | StartCommandInstructions | Markdown contract | Sibling handoff |
| 2.4 | `finish` invocation and sibling ref use unified syntax | FinishCommandInstructions | Markdown contract | Sibling handoff |
| 3.1 | Adapter path via `<skill-directory>/lib/host-runtime` | StartCommandInstructions, FinishCommandInstructions | Dispatcher binding | Host operations |
| 3.2 | No `skills/lib/host-runtime` in `finish` | FinishCommandInstructions | Markdown contract | — |
| 3.3 | No legacy asset paths | StartCommandInstructions, FinishCommandInstructions | Markdown contract | — |
| 3.4 | `workspace-id-for-path.sh` in `kp-issue/lib` | BehavioralTests | Filesystem contract | — |
| 4.1 | Tests read canonical command files | BehavioralTests | unittest | Contract checks |
| 4.2 | Start/finish adapter/script tests use `kp-issue`; assert syntax/no legacy | BehavioralTests | unittest | Contract checks |
| 4.3 | Host-runtime prompt sample uses `/kp-issue start ASK-3` | BehavioralTests | unittest | Contract checks |
| 4.4 | Affected modules and full suite pass | BehavioralTests | unittest | Verification |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| StartCommandInstructions | Command Markdown | Canonical `/kp-issue start <issue-key>` workflow | 1.1, 1.3, 2.1, 2.2, 2.3, 3.1, 3.3 | Dispatcher binding (P0), kp-issue adapter path (P1) | Markdown contract |
| FinishCommandInstructions | Command Markdown | Canonical `/kp-issue finish ...` workflow | 1.2, 1.4, 2.1, 2.4, 3.1, 3.2, 3.3 | Dispatcher binding (P0), kp-issue adapter path (P1) | Markdown contract |
| BehavioralTests | Tests | Verify migrated command files and assets | 3.4, 4.1, 4.2, 4.3, 4.4 | Command files (P0), kp-issue assets (P0) | unittest |

### Command Markdown

#### StartCommandInstructions

| Field | Detail |
|-------|--------|
| Intent | Canonical instruction set for `/kp-issue start <issue-key>` |
| Requirements | 1.1, 1.3, 2.1, 2.2, 2.3, 3.1, 3.3 |

**Responsibilities & Constraints**
- File: `skills/kp-issue/commands/start.md`.
- Retitle `# kp-issue-start` to `# kp-issue start` and add an `## Arguments`
  section with `Invocation: /kp-issue start <issue-key>` and the existing
  first-positional-token issue key parsing rule.
- Preserve the existing Rules, Worktree gate, Skill selection policy,
  Instructions, and Managed host automation workflow verbatim except for legacy
  name renames:
  - Rule 4: closing an issue is reserved for `kp-issue finish`.
  - Instruction 8: specification produced during `kp-issue plan`.
  - Managed host automation step 2: launcher arguments for both `herdr-tui` and
    `herdr-desktop` become `'/skill:kp-issue start <issue-key>'`.
  - Managed host automation step 3: run `kp-issue finish <issue-key>` after
    review.
- Keep `<skill-directory>/lib/host-runtime` references; the dispatcher binds
  `<skill-directory>` to `skills/kp-issue/`.
- No legacy `kp-issue-start`, `kp-issue-finish`, or `/skill:kp-issue-start`
  tokens remain.

**Implementation Notes**
- Integration: loaded by `skills/kp-issue/SKILL.md` after command dispatch.
- Validation: tests assert the canonical file path, the new invocation and
  launcher strings, preserved gate/handoff markers, and absence of legacy names,
  legacy asset paths, and direct host invocations.
- Risks: an incomplete rename leaves a legacy token; tests assert absence
  across the whole file.

#### FinishCommandInstructions

| Field | Detail |
|-------|--------|
| Intent | Canonical instruction set for `/kp-issue finish ...` |
| Requirements | 1.2, 1.4, 2.1, 2.4, 3.1, 3.2, 3.3 |

**Responsibilities & Constraints**
- File: `skills/kp-issue/commands/finish.md`.
- Retitle `# kp-issue-finish` to `# kp-issue finish` and update the invocation
  line to `/kp-issue finish --issue <issue-key> --base <base-branch> [--cancel]
  [-y]`.
- Replace Rule 4's `skills/lib/host-runtime` with
  `<skill-directory>/lib/host-runtime`.
- Replace the commit-example sibling reference `kp-issue-start skill` with
  `kp-issue start`.
- Keep `.kp-issue-finish.json` unchanged as the repository settings filename.
- Keep `<skill-directory>/lib/host-runtime` in all workflow steps and preserve
  every existing rule, argument parsing rule, closeout checklist item,
  terminal-status verification step, cancel workflow, merge workflow, knowledge
  section, report template, and stop condition.
- No legacy `kp-issue-start` or `kp-issue-finish` skill references remain
  (except `.kp-issue-finish.json`).

**Implementation Notes**
- Integration: loaded by `skills/kp-issue/SKILL.md` after command dispatch.
- Validation: tests assert the canonical file path, unified invocation,
  bundled adapter path, absence of `skills/lib/host-runtime` and legacy names
  (exempting `.kp-issue-finish.json`), and presence of the preserved
  checklist, review gate, cancel flow, and report markers.
- Risks: `.kp-issue-finish.json` contains the legacy token as a substring;
  assertions must exempt it while still forbidding legacy skill references.

### Tests

#### BehavioralTests

| Field | Detail |
|-------|--------|
| Intent | Verify migrated command files and bundled asset execution |
| Requirements | 3.4, 4.1, 4.2, 4.3, 4.4 |

**Responsibilities & Constraints**
- `tests/test_issue_skills.py`:
  - Start tests read `skills/kp-issue/commands/start.md`; assert
    `# kp-issue start`, `Invocation: /kp-issue start <issue-key>`, unified
    launcher and sibling strings, preserved worktree-gate/skill-selection/
    spec-handoff markers, bundled `<skill-directory>/lib/host-runtime`, and
    absence of legacy names and asset paths.
  - Finish tests read `skills/kp-issue/commands/finish.md`; assert unified
    invocation and sibling strings, bundled adapter reference, preserved
    terminal-status/cleanup/knowledge/report markers, `.kp-issue-finish.json`
    preserved, and absence of legacy names (excluding the settings filename)
    and legacy asset paths.
  - Start/finish adapter and script tests call the `kp-issue` skill path
    (`script_result("kp-issue", ...)`, `runtime_result("kp-issue", ...)`) so
    `skills/kp-issue/lib/host-runtime` and `skills/kp-issue/scripts/script.sh`
    are exercised.
  - Leave unrelated legacy-layout assertions owned by ASK-33/ASK-37 unchanged.
- `tests/test_host_runtime.py`: the `agent-prompt` sample uses
  `/kp-issue start ASK-3`; legacy vendored-copy parity loops stay unchanged.
- Full suite remains green.

**Implementation Notes**
- Integration: existing test helpers; no new test framework.
- Validation: run the two affected modules, then
  `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Risks: legacy-name assertions must not match `.kp-issue-finish.json`; assert
  the filename separately and forbid legacy skill references with a targeted
  pattern.

## Testing Strategy

- **Unit / contract tests**: start and finish static instruction contracts in
  `tests/test_issue_skills.py`, including legacy-name absence and unified
  syntax.
- **Adapter/script tests**: `kp-issue/lib/host-runtime` and
  `kp-issue/scripts/script.sh` worktree, agent-start, workspace-lookup,
  workspace-close, and worktree-remove behavior for the start/finish workflows.
- **Regression**: full repository `unittest` discovery stays green.
