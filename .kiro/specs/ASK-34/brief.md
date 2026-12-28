# Brief: ASK-34

## Problem

The `kp-issue new` and `kp-issue plan` subcommands are dispatched through
`skills/kp-issue/commands/new.md` and `skills/kp-issue/commands/plan.md`, but
those canonical files are straight copies of the legacy
`skills/kp-issue-new/SKILL.md` and `skills/kp-issue-plan/SKILL.md` bodies.
They still tell the agent to invoke and hand off through the legacy names
(`/kp-issue-new`, `/kp-issue-plan`, `/skill:kp-issue-plan`, `kp-issue-plan`,
`kp-issue-start`), and the behavioral tests still read the legacy skill files
and exercise legacy adapter/script paths. Running `/kp-issue new` or
`/kp-issue plan` therefore still directs the workflow at the old entrypoints.

## Current State

- ASK-33 added `skills/kp-issue/SKILL.md` (dispatcher), copied all five legacy
  instruction bodies into `skills/kp-issue/commands/<command>.md`, and bundled
  the shared runtime under `skills/kp-issue/{lib,scripts}`.
- `commands/new.md` has no invocation line and still references
  `kp-issue-plan` / `kp-issue-start` in Rule 2 and Workflow steps 10–11.
- `commands/plan.md` is titled `# kp-issue-plan`, documents
  `/kp-issue-plan <issue-key>`, launches with `'/skill:kp-issue-plan <issue-key>'`,
  and hands off to `kp-issue-start`.
- `tests/test_issue_skills.py` reads `skills/kp-issue-new/SKILL.md` and
  `skills/kp-issue-plan/SKILL.md` and calls `kp-issue-plan` adapter paths.
- `tests/test_kp_issue_plan_zoxide.py` points at
  `skills/kp-issue-plan/scripts/zx-import.sh`.
- Legacy `skills/kp-issue-{new,plan}/` directories, `config.yaml`, and
  `docs/skill-dependencies.md` are untouched by ASK-33 and belong to sibling
  issues ASK-37 and ASK-38.

## Desired Outcome

- `skills/kp-issue/commands/new.md` and `commands/plan.md` are the canonical
  instruction sets for `/kp-issue new <inputs>` and `/kp-issue plan <issue-key>`.
- Every invocation, launcher, and cross-skill handoff in both files uses the
  unified syntax: `/kp-issue new`, `/kp-issue plan`, `/skill:kp-issue plan`,
  `kp-issue plan`, and `kp-issue start`; no legacy `kp-issue-new`,
  `kp-issue-plan`, or `kp-issue-start` names remain in either file.
- Both files reference the adapter and scripts through the `kp-issue` skill's
  bundled paths (`<skill-directory>/lib/host-runtime`,
  `<skill-directory>/scripts/zx-import.sh`), which resolve inside
  `skills/kp-issue/` via the dispatcher's `<skill-directory>` binding.
- `tests/test_issue_skills.py` reads the migrated command files and exercises
  the `kp-issue` adapter/scripts for the new/plan contracts;
  `tests/test_kp_issue_plan_zoxide.py` points at
  `skills/kp-issue/scripts/zx-import.sh`.
- All existing rules, argument parsing, confirmation gates, status transitions,
  and stop conditions are preserved verbatim in behavior.

## Approach

Chosen — **Approach A: in-place canonical migration.**

- Treat the existing `skills/kp-issue/commands/new.md` and
  `skills/kp-issue/commands/plan.md` as canonical (already staged by ASK-33)
  and edit them in place: rename invocation syntax, launcher arguments,
  cross-skill handoffs, and explicit adapter/script paths. Add an explicit
  `Invocation: /kp-issue new <inputs>` line to `new.md` and retitle `plan.md`
  to `# kp-issue plan`.
- Update the two named behavioral test modules to read the canonical command
  files and use `skills/kp-issue/lib/host-runtime`,
  `skills/kp-issue/scripts/script.sh`, and
  `skills/kp-issue/scripts/zx-import.sh`, asserting the new invocation strings
  and absence of legacy references in the migrated instructions.
- Leave legacy `skills/kp-issue-{new,plan}/` directories, `config.yaml`,
  `AGENTS.md`, and docs untouched; ASK-37 thins the legacy skills and ASK-38
  updates repo wiring and docs.

Rejected — **Approach B: delete the legacy skill directories now.** Breaks the
decomposition agreed in ASK-37 (thin compatibility entry points kept until the
user removes them) and removes legacy entrypoints before ASK-38 updates docs and
wiring.

Rejected — **Approach C: keep legacy `SKILL.md` files canonical.** Contradicts
the issue goal that canonical subcommand instructions live under
`skills/kp-issue/`.

## Scope

- **In**:
  - `skills/kp-issue/commands/new.md` and `skills/kp-issue/commands/plan.md`.
  - `tests/test_issue_skills.py` new/plan behavioral tests.
  - `tests/test_kp_issue_plan_zoxide.py`.
  - `.kiro/specs/ASK-34/` (this brief and generated spec documents).
- **Out**:
  - Deleting or editing legacy `skills/kp-issue-{new,plan}/` directories
    (ASK-37).
  - `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`,
    `docs/skill-dependencies.md`, `README.md` (ASK-38).
  - Migrating `start`, `finish`, or `rename` commands (ASK-35, ASK-36).
  - Changing workflow semantics, argument parsing, or gate behavior.
  - Changing `skills/kp-issue/lib/`, `skills/kp-issue/scripts/`, or
    `skills/kp-issue/SKILL.md`.

## Boundary Candidates

- Canonical instruction migration (`commands/new.md`, `commands/plan.md`).
- Behavioral test migration (`test_issue_skills.py`,
  `test_kp_issue_plan_zoxide.py`).

## Out of Boundary

- Legacy skill compatibility wrappers and their deletion.
- Repository-wide config, docs, dependency matrix, and inventory counts.
- Host-runtime adapter or wrapper behavior changes.

## Upstream / Downstream

- **Upstream**: ASK-33 dispatcher and bundled assets in `skills/kp-issue/`;
  existing legacy instruction bodies used as the behavior source.
- **Downstream**: ASK-37 legacy thin entry points, ASK-38 wiring/docs/tests
  that will assert the new canonical layout.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/ASK-33/` (dispatcher and shared bundle creation),
  `docs/specs/ASK-30/` (rename command contract), and the sibling migration
  issues ASK-35–ASK-38. No existing spec is rewritten.

## Constraints

- No behavior change: every rule, argument parsing rule, confirmation gate,
  status transition, and stop condition in the legacy instructions must remain.
- Keep `<skill-directory>` path references resolving to the `kp-issue` skill
  directory per the dispatcher contract.
- Preserve Markdown structure and style; edit only the migrated command files
  and the two named test modules.
- Verification: affected unittest modules and the full repository suite must
  stay green; `docs/specs/` historical specs are not modified.
