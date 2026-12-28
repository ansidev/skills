# Requirements: ASK-35

## Project Description

The `kp-issue start` and `kp-issue finish` subcommands are dispatched through
`skills/kp-issue/commands/start.md` and `skills/kp-issue/commands/finish.md`,
but those canonical files are still straight copies of the legacy
`skills/kp-issue-start/SKILL.md` and `skills/kp-issue-finish/SKILL.md` bodies.
They still tell the agent to invoke, launch, and hand off through legacy names
(`kp-issue-start`, `kp-issue-finish`, `/skill:kp-issue-start`), and
`commands/finish.md` points at the pre-consolidation `skills/lib/host-runtime`
adapter instead of the bundled `kp-issue` adapter. The behavioral tests still
read the legacy skill files and exercise legacy adapter/script paths.

Move the `kp-issue-start` and `kp-issue-finish` workflows into `kp-issue start`
and `kp-issue finish` without behavior change: rename invocation syntax,
launcher arguments, and cross-skill/sibling-skill references, point adapter
references at the `kp-issue` skill's bundled assets, and update the behavioral
tests that read or execute the moved workflows.

## Boundary Context

- **In scope**: `skills/kp-issue/commands/start.md`,
  `skills/kp-issue/commands/finish.md`, the start/finish tests in
  `tests/test_issue_skills.py`, and the migrated-command invocation sample in
  `tests/test_host_runtime.py`.
- **Out of scope**: legacy `skills/kp-issue-{start,finish}/` directories
  (ASK-37), `skills/kp-issue/commands/rename.md` (ASK-36), `config.yaml`,
  `AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`,
  `README.md` (ASK-38), and migrating the `rename` subcommand.
- **Adjacent expectations**: the ASK-33 dispatcher
  (`skills/kp-issue/SKILL.md`) binds `<skill-directory>` to the `kp-issue`
  skill directory before loading `commands/<command>.md`; ASK-34 already
  migrated `commands/new.md` and `commands/plan.md`; legacy skills remain
  present and invokable until ASK-37 thins them. No workflow semantics, gates,
  settings filenames, or stop conditions change.

## Requirements

### Requirement 1: Canonical `start` and `finish` subcommand instructions

**Objective:** As an operator invoking the unified `kp-issue` skill, I want
the `start` and `finish` workflows documented canonically under
`skills/kp-issue/`, so that `/kp-issue start` and `/kp-issue finish` are
self-describing without pointing at legacy skills.

#### Acceptance Criteria

1.1 The `skills/kp-issue/commands/start.md` file shall be the canonical
instruction set for `/kp-issue start <issue-key>`, titled for the `kp-issue
start` subcommand, and shall state that invocation and first-positional-token
issue key parsing.

1.2 The `skills/kp-issue/commands/finish.md` file shall be the canonical
instruction set for
`/kp-issue finish --issue <issue-key> --base <base-branch> [--cancel] [-y]`,
titled for the `kp-issue finish` subcommand, and shall state that invocation
and its existing argument parsing rules.

1.3 The canonical `start` instructions shall preserve every existing rule,
worktree gate, skill selection policy, specification handoff, Kanpal
assignment and status transition, comment requirement, commit rule, and stop
condition of the legacy `kp-issue-start` workflow.

1.4 The canonical `finish` instructions shall preserve every existing rule,
argument parsing rule, closeout checklist, terminal-status verification,
cancel workflow, merge workflow, knowledge recording, knowledge review gate,
lessons learned, report output format, and stop condition of the legacy
`kp-issue-finish` workflow, including the `.kp-issue-finish.json` settings
filename unchanged.

### Requirement 2: Unified invocation and handoff syntax

**Objective:** As an operator, I want every invocation, launch, and handoff in
the migrated workflows to use the unified `kp-issue` syntax, so that following
the instructions never redirects me to a legacy entrypoint.

#### Acceptance Criteria

2.1 The `start` and `finish` canonical instructions shall contain no legacy
skill invocation or handoff names (`kp-issue-start`, `kp-issue-finish`, or
`/skill:kp-issue-start`), except for the unchanged `.kp-issue-finish.json`
settings filename in `finish`.

2.2 When the `start` workflow launches an implementation agent on `herdr-tui`
or `herdr-desktop`, the launch arguments shall invoke the `kp-issue start`
subcommand (`'/skill:kp-issue start <issue-key>'`).

2.3 The `start` workflow's references to sibling workflows shall name
`kp-issue finish <issue-key>` and `kp-issue plan` instead of legacy skill
names.

2.4 The `finish` workflow shall document `/kp-issue finish ...` as its
invocation and its sibling-workflow reference shall name `kp-issue start`
instead of the legacy skill name.

### Requirement 3: Bundled `kp-issue` asset references

**Objective:** As a maintainer, I want the migrated workflows to reference the
`kp-issue` skill's bundled adapter, so that the commands never point at
pre-consolidation or legacy per-skill copies.

#### Acceptance Criteria

3.1 The `start` and `finish` canonical instructions shall reference the host
runtime adapter through `<skill-directory>/lib/host-runtime`, which the
dispatcher binds to `skills/kp-issue/lib/host-runtime`.

3.2 The `finish` canonical instructions shall not reference the
pre-consolidation `skills/lib/host-runtime` path.

3.3 The `start` and `finish` canonical instructions shall not reference legacy
skill asset paths (`skills/kp-issue-start/...`, `skills/kp-issue-finish/...`,
or `<skill-directory>/../kp-issue-*/...`).

3.4 The `workspace-id-for-path.sh` helper shall remain available at
`skills/kp-issue/lib/workspace-id-for-path.sh` for the bundled `kp-issue` lib
directory.

### Requirement 4: Behavioral tests for migrated workflows

**Objective:** As a maintainer, I want the behavioral tests to exercise the
migrated command files and bundled `kp-issue` assets, so that the migration is
verified and legacy references cannot silently return.

#### Acceptance Criteria

4.1 The start and finish tests in `tests/test_issue_skills.py` shall read
`skills/kp-issue/commands/start.md` and
`skills/kp-issue/commands/finish.md` instead of the legacy skill files.

4.2 The start and finish adapter/script tests in
`tests/test_issue_skills.py` shall execute `skills/kp-issue/lib/host-runtime`
and `skills/kp-issue/scripts/script.sh` through the `kp-issue` skill path and
shall assert the new invocation and launcher strings and the absence of legacy
references in the migrated instructions.

4.3 The migrated-command invocation sample in `tests/test_host_runtime.py`
shall use `/kp-issue start ASK-3`.

4.4 The affected test modules and the full repository test suite
(`python3 -m unittest discover -s tests -p 'test_*.py'`) shall pass after the
migration.
