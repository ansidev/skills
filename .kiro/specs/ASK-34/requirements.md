# Requirements: ASK-34

## Project Description

The `kp-issue new` and `kp-issue plan` subcommands are dispatched through
`skills/kp-issue/commands/new.md` and `skills/kp-issue/commands/plan.md`, but
those canonical files are still straight copies of the legacy
`skills/kp-issue-new/SKILL.md` and `skills/kp-issue-plan/SKILL.md` bodies. They
still tell the agent to invoke and hand off through legacy names
(`/kp-issue-new`, `/kp-issue-plan`, `/skill:kp-issue-plan`, `kp-issue-plan`,
`kp-issue-start`), and the behavioral tests still read the legacy skill files
and exercise legacy adapter/script paths.

Move the `kp-issue-new` and `kp-issue-plan` workflows into `kp-issue new` and
`kp-issue plan` without behavior change: rename invocation syntax, launcher
arguments, and cross-skill handoffs, point adapter and script references at the
`kp-issue` skill's bundled assets, and update the behavioral tests that read
or execute the moved workflows.

## Boundary Context

- **In scope**: `skills/kp-issue/commands/new.md`,
  `skills/kp-issue/commands/plan.md`, the new/plan tests in
  `tests/test_issue_skills.py`, and `tests/test_kp_issue_plan_zoxide.py`.
- **Out of scope**: legacy `skills/kp-issue-{new,plan}/` directories (ASK-37),
  `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`, `README.md` (ASK-38), and migrating the
  `start`, `finish`, or `rename` subcommands (ASK-35, ASK-36).
- **Adjacent expectations**: the ASK-33 dispatcher
  (`skills/kp-issue/SKILL.md`) binds `<skill-directory>` to the `kp-issue`
  skill directory before loading `commands/<command>.md`; legacy skills remain
  present and invokable until ASK-37 thins them. No workflow semantics, gates,
  or stop conditions change.

## Requirements

### Requirement 1: Canonical `new` and `plan` subcommand instructions

**Objective:** As an operator invoking the unified `kp-issue` skill, I want
the `new` and `plan` workflows documented canonically under `skills/kp-issue/`,
so that `/kp-issue new` and `/kp-issue plan` are self-describing without
pointing at legacy skills.

#### Acceptance Criteria

1.1 The `skills/kp-issue/commands/new.md` file shall be the canonical
instruction set for `/kp-issue new <inputs>` and shall state that invocation.

1.2 The `skills/kp-issue/commands/plan.md` file shall be the canonical
instruction set for `/kp-issue plan <issue-key>`, titled for the `kp-issue plan`
subcommand, and shall document the invocation and first-positional-token issue
key parsing.

1.3 The canonical `new` instructions shall preserve every existing rule,
confirmation gate (including the mandatory draft confirmation and the
post-creation exit gate with "Start planning" and "Not now" choices), and stop
condition of the legacy `kp-issue-new` workflow.

1.4 The canonical `plan` instructions shall preserve every existing rule,
argument parsing rule, discovery/specification approval gate, `planning-context`
routing rule, `--no-reuse` launch rule, worktree revalidation, and stop
condition of the legacy `kp-issue-plan` workflow.

### Requirement 2: Unified invocation and handoff syntax

**Objective:** As an operator, I want every invocation and handoff in the
migrated workflows to use the unified `kp-issue` syntax, so that following the
instructions never redirects me to a legacy entrypoint.

#### Acceptance Criteria

2.1 The `new` and `plan` canonical instructions shall contain no legacy
invocation or handoff names (`kp-issue-new`, `kp-issue-plan`, `kp-issue-start`,
or `/skill:kp-issue-plan`).

2.2 When the `new` workflow hands off to planning or implementation, the
instructions shall name `kp-issue plan <issue-key>` and
`kp-issue start <issue-key>` respectively.

2.3 When the `plan` workflow launches a planning agent on `herdr-tui` or
`herdr-desktop`, the launch arguments shall invoke the `kp-issue plan`
subcommand (`'/skill:kp-issue plan <issue-key>'`).

2.4 When the `plan` workflow completes with the issue verified in `todo`, the
instructions shall ask whether to proceed with `kp-issue start <issue-key>` and
shall keep the existing Yes/No handling and manual fallback text in the new
syntax.

### Requirement 3: Bundled `kp-issue` asset references

**Objective:** As a maintainer, I want the migrated workflows to reference the
`kp-issue` skill's bundled adapter and scripts, so that the commands never
point at legacy per-skill copies.

#### Acceptance Criteria

3.1 The `new` and `plan` canonical instructions shall reference the host
runtime adapter through `<skill-directory>/lib/host-runtime`, which the
dispatcher binds to `skills/kp-issue/lib/host-runtime`.

3.2 The `plan` canonical instructions shall reference the zoxide importer
through `<skill-directory>/scripts/zx-import.sh`, which the dispatcher binds to
`skills/kp-issue/scripts/zx-import.sh`.

3.3 The `new` and `plan` canonical instructions shall not reference legacy
skill asset paths (`skills/kp-issue-new/...`, `skills/kp-issue-plan/...`, or
`<skill-directory>/../kp-issue-*/...`).

### Requirement 4: Behavioral tests for migrated workflows

**Objective:** As a maintainer, I want the behavioral tests to exercise the
migrated command files and bundled `kp-issue` assets, so that the migration is
verified and legacy references cannot silently return.

#### Acceptance Criteria

4.1 The new and plan tests in `tests/test_issue_skills.py` shall read
`skills/kp-issue/commands/new.md` and
`skills/kp-issue/commands/plan.md` instead of the legacy skill files.

4.2 The plan adapter tests in `tests/test_issue_skills.py` shall execute
`skills/kp-issue/lib/host-runtime` through the `kp-issue` skill path and shall
assert the new invocation and handoff strings and the absence of legacy
references in the migrated instructions.

4.3 The `tests/test_kp_issue_plan_zoxide.py` tests shall execute
`skills/kp-issue/scripts/zx-import.sh`.

4.4 The affected test modules and the full repository test suite
(`python3 -m unittest discover -s tests -p 'test_*.py'`) shall pass after the
migration.
