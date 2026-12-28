# Brief: ASK-35

## Problem

The `kp-issue start` and `kp-issue finish` subcommands are dispatched through
`skills/kp-issue/commands/start.md` and `skills/kp-issue/commands/finish.md`,
but those canonical files are straight copies of the legacy
`skills/kp-issue-start/SKILL.md` and `skills/kp-issue-finish/SKILL.md` bodies.
They still tell the agent to invoke, launch, and hand off through the legacy
names (`kp-issue-start`, `kp-issue-finish`, `/skill:kp-issue-start`), and
`commands/finish.md` points at the pre-consolidation `skills/lib/host-runtime`
adapter instead of the bundled `kp-issue` adapter. The behavioral tests still
read the legacy skill files and exercise legacy adapter/script paths. Running
`/kp-issue start` or `/kp-issue finish` therefore still directs the workflow
at the old entrypoints and old adapter locations.

## Current State

- ASK-33 added `skills/kp-issue/SKILL.md` (dispatcher), copied all five legacy
  instruction bodies into `skills/kp-issue/commands/<command>.md`, and bundled
  the shared runtime under `skills/kp-issue/{lib,scripts}`, including
  `lib/workspace-id-for-path.sh`.
- ASK-34 migrated `commands/new.md` and `commands/plan.md` to unified syntax
  and canonical tests.
- `commands/start.md` is titled `# kp-issue-start`, has no invocation line,
  launches with `'/skill:kp-issue-start <issue-key>'`, and refers to
  `kp-issue-finish` and `kp-issue-plan` by legacy skill names.
- `commands/finish.md` is titled `# kp-issue-finish`, documents
  `/kp-issue-finish --issue ...`, Rule 4 names the shared
  `skills/lib/host-runtime` adapter, and the commit example names the
  `kp-issue-start` skill. Its `.kp-issue-finish.json` settings filename is a
  user-facing contract that must stay unchanged.
- `tests/test_issue_skills.py` start tests read
  `skills/kp-issue-start/SKILL.md` and execute `kp-issue-start` scripts and
  adapter; finish tests read `skills/kp-issue-finish/SKILL.md` and execute
  `kp-issue-finish` scripts. `tests/test_host_runtime.py` uses the legacy
  `/kp-issue-start ASK-3` prompt sample.
- Legacy `skills/kp-issue-{start,finish}/` directories, `rename` migration,
  `config.yaml`, and `docs/` are untouched and belong to sibling issues
  ASK-36, ASK-37, and ASK-38.

## Desired Outcome

- `skills/kp-issue/commands/start.md` and `commands/finish.md` are the
  canonical instruction sets for `/kp-issue start <issue-key>` and
  `/kp-issue finish --issue <issue-key> --base <base-branch> [--cancel] [-y]`.
- Every invocation, launcher, and cross-skill/sibling-skill reference in both
  files uses the unified syntax: `/kp-issue start`, `/kp-issue finish`,
  `/skill:kp-issue start`, `kp-issue finish`, and `kp-issue plan`; no legacy
  `kp-issue-start` / `kp-issue-finish` skill references remain (except the
  unchanged `.kp-issue-finish.json` settings filename).
- Both files reference the host runtime adapter through the `kp-issue` skill's
  bundled path (`<skill-directory>/lib/host-runtime`), which resolves inside
  `skills/kp-issue/` via the dispatcher's `<skill-directory>` binding; no
  `skills/lib/host-runtime` or legacy skill asset path remains.
- `tests/test_issue_skills.py` reads the migrated command files and exercises
  the `kp-issue` adapter/scripts for the start/finish contracts;
  `tests/test_host_runtime.py` uses the unified invocation sample.
- All existing rules, worktree gate, Kanpal transitions, knowledge review
  gates, closeout checklist, cancel flow, argument parsing, and stop
  conditions are preserved verbatim in behavior.

## Approach

Chosen — **Approach A: in-place canonical migration.**

- Treat the existing `skills/kp-issue/commands/start.md` and
  `commands/finish.md` as canonical (already staged by ASK-33) and edit them
  in place: retitle, add/update invocation lines, rename launcher arguments,
  cross-skill/sibling-skill references, and the finish adapter reference. Keep
  `<skill-directory>/lib/host-runtime` and `.kp-issue-finish.json`.
- Update `tests/test_issue_skills.py` to read the canonical command files and
  execute `skills/kp-issue/lib/host-runtime` and
  `skills/kp-issue/scripts/script.sh`, asserting the new invocation strings,
  bundled asset paths, and absence of legacy skill references/asset paths.
  Update `tests/test_host_runtime.py`'s migrated-command prompt sample.
- Leave legacy `skills/kp-issue-{start,finish}/` directories, `rename.md`,
  `config.yaml`, `AGENTS.md`, and docs untouched; ASK-36 migrates rename,
  ASK-37 thins the legacy skills, and ASK-38 updates repo wiring and docs.

Rejected — **Approach B: delete the legacy skill directories now.** Breaks the
decomposition agreed in ASK-37 (thin compatibility entry points kept until the
user removes them) and removes legacy entrypoints before ASK-38 updates docs and
wiring.

Rejected — **Approach C: keep legacy `SKILL.md` files canonical.** Contradicts
the issue goal that canonical subcommand instructions live under
`skills/kp-issue/`.

## Scope

- **In**:
  - `skills/kp-issue/commands/start.md` and
    `skills/kp-issue/commands/finish.md`.
  - `tests/test_issue_skills.py` start/finish behavioral tests.
  - `tests/test_host_runtime.py` migrated-command invocation sample.
  - `.kiro/specs/ASK-35/` (this brief and generated spec documents).
- **Out**:
  - Deleting or editing legacy `skills/kp-issue-{start,finish}/` directories
    (ASK-37).
  - `skills/kp-issue/commands/rename.md` (ASK-36).
  - `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`,
    `docs/skill-dependencies.md`, `README.md` (ASK-38).
  - Changing workflow semantics, argument parsing, settings filename, or gate
    behavior.
  - Changing `skills/kp-issue/lib/`, `skills/kp-issue/scripts/`,
    `skills/kp-issue/SKILL.md`, or `skills/kp-issue/commands/{new,plan}.md`.

## Boundary Candidates

- Canonical instruction migration (`commands/start.md`, `commands/finish.md`).
- Behavioral test migration (`test_issue_skills.py`, `test_host_runtime.py`).

## Out of Boundary

- Legacy skill compatibility wrappers and their deletion.
- Rename subcommand migration.
- Repository-wide config, docs, dependency matrix, and inventory counts.
- Host-runtime adapter or wrapper behavior changes.

## Upstream / Downstream

- **Upstream**: ASK-33 dispatcher and bundled assets in `skills/kp-issue/`;
  ASK-34 migrated `new`/`plan` command files; existing legacy instruction
  bodies used as the behavior source.
- **Downstream**: ASK-37 legacy thin entry points, ASK-38 wiring/docs/tests
  that will assert the new canonical layout.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/ASK-33/` (dispatcher and shared bundle creation),
  `docs/specs/ASK-34/` (new/plan canonical migration), and the sibling
  migration issues ASK-36–ASK-38. No existing spec is rewritten.

## Constraints

- No behavior change: every rule, argument parsing rule, confirmation gate,
  status transition, closeout checklist item, cancel flow, and stop condition
  in the legacy instructions must remain.
- `.kp-issue-finish.json` is an existing repository settings filename and must
  not be renamed.
- Keep `<skill-directory>` path references resolving to the `kp-issue` skill
  directory per the dispatcher contract.
- Preserve Markdown structure and style; edit only the migrated command files
  and the named test modules.
- Verification: affected unittest modules and the full repository suite must
  stay green; `docs/specs/` historical specs are not modified.
