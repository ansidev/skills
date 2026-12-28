# Design Document — ASK-34

## Overview

Migrate the `new` and `plan` workflows from the legacy `kp-issue-new` /
`kp-issue-plan` invocation names to the canonical `skills/kp-issue/commands/`
instruction files already staged by ASK-33. The change is an in-place content
migration of two Markdown command files plus their behavioral tests; it adds
no new runtime, adapter, or configuration behavior.

**Purpose**: `/kp-issue new` and `/kp-issue plan` must instruct the agent with
unified syntax and bundled `kp-issue` asset paths instead of legacy entrypoints.
**Users**: operators invoking `/kp-issue new <inputs>` and
`/kp-issue plan <issue-key>`; maintainers running the test suite.
**Impact**: edits `skills/kp-issue/commands/new.md`,
`skills/kp-issue/commands/plan.md`, `tests/test_issue_skills.py`, and
`tests/test_kp_issue_plan_zoxide.py`.

### Goals

- Both canonical command files use only unified invocation and handoff syntax.
- Both canonical command files reference the `kp-issue` bundled adapter and
  zoxide importer via the dispatcher's `<skill-directory>` binding.
- Behavioral tests read the migrated command files and execute `kp-issue`
  assets; the full suite stays green.

### Non-Goals

- Editing or removing legacy `skills/kp-issue-{new,plan}/` directories.
- Updating `config.yaml`, `AGENTS.md`, docs, or dependency inventories.
- Migrating `start`, `finish`, or `rename` commands.
- Changing dispatcher behavior, adapter internals, or workflow semantics.

## Boundary Commitments

### This Spec Owns

- Canonical Markdown instructions in `skills/kp-issue/commands/new.md` and
  `skills/kp-issue/commands/plan.md`.
- New/plan contract assertions and plan adapter/import tests in
  `tests/test_issue_skills.py` and `tests/test_kp_issue_plan_zoxide.py`.
- Spec records under `.kiro/specs/ASK-34/`.

### Out of Boundary

- Legacy skill directories, their `SKILL.md` bodies, `lib/`, and `scripts/`
  (ASK-37).
- Repository wiring, config, active docs, and inventory parity tests (ASK-38).
- `start`, `finish`, and `rename` subcommand instructions (ASK-35, ASK-36).
- `skills/kp-issue/SKILL.md`, `skills/kp-issue/lib/`, and
  `skills/kp-issue/scripts/` implementation.

### Allowed Dependencies

- The ASK-33 dispatcher contract: `<skill-directory>` is bound to the
  `kp-issue` skill directory before `commands/<command>.md` is loaded, and
  remaining tokens are forwarded unchanged as positional inputs.
- The existing bundled assets at `skills/kp-issue/lib/host-runtime` and
  `skills/kp-issue/scripts/zx-import.sh` (read-only).
- The existing Python `unittest` harness and helper methods in
  `tests/test_issue_skills.py`.

### Revalidation Triggers

- Changing the dispatcher's `<skill-directory>` binding or command table.
- Moving `lib/host-runtime`, `scripts/zx-import.sh`, or `commands/*.md`.
- Removing or thinning legacy `kp-issue-{new,plan}` directories in ASK-37.
- Renaming the `kp-issue plan` / `kp-issue start` invocation syntax.

## Architecture

### Existing Architecture Analysis

`skills/kp-issue/SKILL.md` maps `new` and `plan` to
`<skill-directory>/commands/new.md` and `commands/plan.md`, binds
`<skill-directory>` to the `kp-issue` skill directory, and forwards remaining
tokens as inputs. ASK-33 copied the legacy instruction bodies into those files
verbatim (minus frontmatter), so they still name legacy skills and paths.

### Architecture Pattern & Boundary Map

No structural change: the migration edits the two canonical Markdown leaves and
the tests that read them. The dispatcher and bundled assets remain unchanged.

```mermaid
graph LR
    Operator --> Dispatcher[kp-issue dispatcher]
    Dispatcher --> NewCmd[commands new.md]
    Dispatcher --> PlanCmd[commands plan.md]
    NewCmd --> PlanCmd
    NewCmd --> StartCmd[kp-issue start command]
    PlanCmd --> StartCmd
    PlanCmd --> Adapter[kp-issue lib host-runtime]
    PlanCmd --> ZxImport[kp-issue scripts zx-import.sh]
```

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Instructions | Markdown agent command files | Canonical `new` / `plan` workflows | Existing style and structure preserved |
| Tests | Python `unittest` | Contract and behavior verification | Existing harness |

## File Structure Plan

### Modified Files

- `skills/kp-issue/commands/new.md` — canonical `new` instructions; add
  explicit invocation line and rename legacy handoff names to `kp-issue plan`
  and `kp-issue start`.
- `skills/kp-issue/commands/plan.md` — canonical `plan` instructions; retitle
  to `# kp-issue plan`, rename invocation/argument/launcher/handoff references,
  keep `<skill-directory>/lib/host-runtime` and
  `<skill-directory>/scripts/zx-import.sh`.
- `tests/test_issue_skills.py` — new/plan tests read
  `skills/kp-issue/commands/{new,plan}.md`; plan adapter tests use the
  `kp-issue` adapter; assertions verify unified syntax and no legacy names.
- `tests/test_kp_issue_plan_zoxide.py` — `SCRIPT` points at
  `skills/kp-issue/scripts/zx-import.sh`.

### New Files

- `.kiro/specs/ASK-34/brief.md`, `requirements.md`, `design.md`, `research.md`,
  `tasks.md`, `spec.json` — this specification.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Canonical `new` instructions and invocation | NewCommandInstructions | Markdown contract | `/kp-issue new` dispatch |
| 1.2 | Canonical `plan` instructions and invocation | PlanCommandInstructions | Markdown contract | `/kp-issue plan` dispatch |
| 1.3 | Preserve `new` rules and gates | NewCommandInstructions | Markdown contract | New workflow |
| 1.4 | Preserve `plan` rules, gates, launch, revalidation | PlanCommandInstructions | Markdown contract | Plan workflow |
| 2.1 | No legacy names in either file | NewCommandInstructions, PlanCommandInstructions | Markdown contract | — |
| 2.2 | `new` handoffs to `kp-issue plan` / `kp-issue start` | NewCommandInstructions | Markdown contract | New post-creation gate |
| 2.3 | `plan` launcher uses `/skill:kp-issue plan` | PlanCommandInstructions | Launch arguments | TUI/desktop launch |
| 2.4 | `plan` final question uses `kp-issue start` | PlanCommandInstructions | Markdown contract | Final proceed gate |
| 3.1 | Adapter path via `<skill-directory>/lib/host-runtime` | NewCommandInstructions, PlanCommandInstructions | Dispatcher binding | Host operations |
| 3.2 | Zoxide importer via `<skill-directory>/scripts/zx-import.sh` | PlanCommandInstructions | Dispatcher binding | Worktree registration |
| 3.3 | No legacy asset paths | NewCommandInstructions, PlanCommandInstructions | Markdown contract | — |
| 4.1 | Tests read canonical command files | BehavioralTests | unittest | Contract checks |
| 4.2 | Plan adapter tests use `kp-issue`; assert new syntax/no legacy | BehavioralTests | unittest | Contract checks |
| 4.3 | Zoxide tests execute `kp-issue/scripts/zx-import.sh` | BehavioralTests | unittest | Import behavior |
| 4.4 | Affected modules and full suite pass | BehavioralTests | unittest | Verification |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| NewCommandInstructions | Command Markdown | Canonical `/kp-issue new <inputs>` workflow | 1.1, 1.3, 2.1, 2.2, 3.1, 3.3 | Dispatcher binding (P0), kp-issue adapter path (P1) | Markdown contract |
| PlanCommandInstructions | Command Markdown | Canonical `/kp-issue plan <issue-key>` workflow | 1.2, 1.4, 2.1, 2.3, 2.4, 3.1, 3.2, 3.3 | Dispatcher binding (P0), kp-issue adapter and zx-import (P1) | Markdown contract |
| BehavioralTests | Tests | Verify migrated command files and assets | 4.1, 4.2, 4.3, 4.4 | Command files (P0), kp-issue assets (P0) | unittest |

### Command Markdown

#### NewCommandInstructions

| Field | Detail |
|-------|--------|
| Intent | Canonical instruction set for `/kp-issue new <inputs>` |
| Requirements | 1.1, 1.3, 2.1, 2.2, 3.1, 3.3 |

**Responsibilities & Constraints**
- File: `skills/kp-issue/commands/new.md`.
- Add `Invocation: /kp-issue new <inputs>` near the top, consistent with
  sibling command files.
- Preserve the existing rules, Inputs, and Workflow steps 1–12 verbatim except
  for legacy name renames:
  - Rule 2: worktree created by skill `kp-issue plan`; keep the
    `<skill-directory>/lib/host-runtime` adapter reference.
  - Step 10: "Start planning" choice names `kp-issue plan <issue-key>` and
    `kp-issue start <issue-key>`; "Not now" text keeps its existing behavior.
  - Step 11: invoke `kp-issue plan <issue-key>`; the negative path mentions
    no `kp-issue plan`.
- No legacy `kp-issue-new`, `kp-issue-plan`, or `kp-issue-start` tokens remain.

**Implementation Notes**
- Integration: loaded by `skills/kp-issue/SKILL.md` after command dispatch.
- Validation: tests assert the canonical file path, the new invocation and
  handoff strings, the preserved gate markers, and absence of legacy names and
  direct host invocations.
- Risks: an incomplete rename leaves a legacy token; test asserts absence
  across the whole file.

#### PlanCommandInstructions

| Field | Detail |
|-------|--------|
| Intent | Canonical instruction set for `/kp-issue plan <issue-key>` |
| Requirements | 1.2, 1.4, 2.1, 2.3, 2.4, 3.1, 3.2, 3.3 |

**Responsibilities & Constraints**
- File: `skills/kp-issue/commands/plan.md`.
- Retitle `# kp-issue-plan` to `# kp-issue plan`.
- Replace invocation syntax in the opening, Arguments, and Inputs sections:
  `/kp-issue plan <issue-key>` and "token immediately following
  `/kp-issue plan`".
- Replace legacy handoff references: `kp-issue-start` → `kp-issue start`;
  Rule 9, Step 8.5 question and options, and the manual fallback all use
  `kp-issue start <issue-key>`.
- Replace launcher arguments in Step 3 with
  `'/skill:kp-issue plan <issue-key>'` for both `herdr-tui` and
  `herdr-desktop`.
- Keep `<skill-directory>/lib/host-runtime` and
  `<skill-directory>/scripts/zx-import.sh` references; the dispatcher binds
  `<skill-directory>` to `skills/kp-issue/`.
- Preserve every existing rule, `planning-context` routing branch, `--no-reuse`
  rule, revalidation, approval gate, and stop condition.

**Implementation Notes**
- Integration: loaded by `skills/kp-issue/SKILL.md` after command dispatch.
- Validation: tests assert `planning-context`, `current`/`unknown` routing,
  `--no-reuse`, revalidation markers, new invocation/handoff/launcher strings,
  bundled asset references, and absence of legacy names.
- Risks: launcher string is asserted by tests; changing it without updating
  both tests and command file fails the suite.

### Tests

#### BehavioralTests

| Field | Detail |
|-------|--------|
| Intent | Verify migrated command files and bundled asset execution |
| Requirements | 4.1, 4.2, 4.3, 4.4 |

**Responsibilities & Constraints**
- `tests/test_issue_skills.py`:
  - New tests read `skills/kp-issue/commands/new.md`; assert `kp-issue start`
    and `kp-issue plan` handoffs, kanpal usage, preserved exit gate markers,
    and absence of legacy names and direct host commands.
  - Plan tests read `skills/kp-issue/commands/plan.md`; assert the existing
    routing/reuse/revalidation markers plus unified syntax and bundled asset
    paths.
  - Plan `runtime_result` adapter tests call the `kp-issue` skill path
    (`runtime_result("kp-issue", ...)`) so `skills/kp-issue/lib/host-runtime`
    is exercised for `planning-context`, `worktree-create`, and TUI context
    matching.
  - Leave unrelated legacy-layout assertions owned by ASK-33/ASK-37 unchanged.
- `tests/test_kp_issue_plan_zoxide.py`: `SCRIPT` becomes
  `skills/kp-issue/scripts/zx-import.sh`; existing behavior assertions stay.
- Full suite remains green.

**Implementation Notes**
- Integration: existing test helpers; no new test framework.
- Validation: run the two affected modules, then
  `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Risks: legacy-name assertions must not accidentally match unrelated prose;
  assert on the migrated files only.

## Testing Strategy

- **Unit / contract tests**: new and plan static instruction contracts in
  `tests/test_issue_skills.py`, including legacy-name absence and unified
  syntax.
- **Adapter tests**: `kp-issue/lib/host-runtime` `planning-context` and
  worktree fixture behavior for the plan workflow.
- **Script behavior tests**: `kp-issue/scripts/zx-import.sh` pruning and
  failure reporting in `tests/test_kp_issue_plan_zoxide.py`.
- **Regression**: full repository `unittest` discovery stays green.
