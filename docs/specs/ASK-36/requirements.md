# Requirements: ASK-36

## Project Description

The `kp-issue rename` subcommand is dispatched through
`skills/kp-issue/commands/rename.md`, but that canonical file is still a copy of
the legacy `skills/kp-issue-rename/SKILL.md` body. It tells the agent to invoke
the workflow as `/kp-issue-rename`, is titled `kp-issue-rename`, and the
behavioral tests still read the legacy skill file and exercise the legacy
adapter and script paths.

Move the `kp-issue-rename` workflow into `kp-issue rename` without behavior
change: rename the invocation syntax and title, point adapter and script
references at the `kp-issue` skill's bundled assets, and update the rename
tests that read or execute the moved workflow.

## Boundary Context

- **In scope**: `skills/kp-issue/commands/rename.md` and the rename-related
  tests in `tests/test_issue_skills.py` and `tests/test_host_runtime.py`.
- **Out of scope**: the legacy `skills/kp-issue-rename/` directory (ASK-37),
  `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`, `README.md` (ASK-38), and migrating the `start`
  or `finish` subcommands (ASK-35).
- **Adjacent expectations**: the ASK-33 dispatcher (`skills/kp-issue/SKILL.md`)
  binds `<skill-directory>` to the `kp-issue` skill directory before loading
  `commands/<command>.md`. The legacy skill remains present and invokable until
  ASK-37. No workflow semantics, gates, or stop conditions change.

## Requirements

### Requirement 1: Canonical `rename` subcommand instructions

**Objective:** As an operator invoking the unified `kp-issue` skill, I want the
`rename` workflow documented canonically under `skills/kp-issue/`, so that
`/kp-issue rename` is self-describing without pointing at the legacy skill.

#### Acceptance Criteria

1.1 The `skills/kp-issue/commands/rename.md` file shall be the canonical
instruction set for `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]` and shall state that invocation.

1.2 The `skills/kp-issue/commands/rename.md` file shall be titled for the
`kp-issue rename` subcommand and shall contain no `kp-issue-rename` invocation
or title.

1.3 The canonical `rename` instructions shall preserve every existing rule,
argument parsing rule, pre-flight verification step, conflict check, non-goal,
and stop condition of the legacy `kp-issue-rename` workflow.

### Requirement 2: Bundled adapter and script references

**Objective:** As an operator, I want the `rename` workflow to use the adapter
and scripts bundled with `kp-issue`, so that the subcommand runs without
depending on the legacy skill directory.

#### Acceptance Criteria

2.1 When the `rename` instructions reference the host adapter, the
`rename.md` file shall reference `<skill-directory>/lib/host-runtime` resolved
against the `kp-issue` skill directory.

2.2 When the `rename` instructions reference a bundled script, the `rename.md`
file shall reference `<skill-directory>/scripts/` resolved against the
`kp-issue` skill directory.

2.3 While the workflow runs, the `rename` instructions shall direct every host
lifecycle operation through the bundled adapter and shall not name host
binaries directly.

### Requirement 3: Test contract follows the canonical subcommand

**Objective:** As a maintainer, I want the rename tests to assert the canonical
`kp-issue rename` contract, so that a regression in the moved workflow is
caught by the suite.

#### Acceptance Criteria

3.1 When the test suite checks the rename document contract, the test shall read
`skills/kp-issue/commands/rename.md` and assert the `/kp-issue rename`
invocation.

3.2 When the test suite checks the rename document stop conditions and non-goals,
the test shall assert the same stop-condition and non-goal phrases in
`skills/kp-issue/commands/rename.md`.

3.3 When the test suite checks rename adapter paths, the test shall reference the
`kp-issue` bundled adapter and script paths instead of `skills/kp-issue-rename/`.

3.4 When the full test suite runs, all tests shall pass, and the rename-related
assertions shall fail if the invocation, adapter path, or stop conditions regress.

### Requirement 4: No behavior regression

**Objective:** As an operator, I want the migrated `rename` workflow to behave
exactly as the legacy workflow, so that renaming an issue key stays safe.

#### Acceptance Criteria

4.1 The `rename.md` file shall keep the verify-before-mutating rule: Kanpal
verification and local artifact checks shall complete before any branch,
worktree, workspace, specification file, or tracked reference is changed.

4.2 The `rename.md` file shall keep the conflict rules: an existing `<new-key>`
branch, worktree, specification folder, or host workspace shall stop the run
before any mutation.

4.3 The `rename.md` file shall keep the non-goals: git history and commit
messages are not rewritten, other stale issue keys are not renumbered, and
Kanpal issue descriptions are not edited unless the operator asks.

### Requirement 5: Scope containment

**Objective:** As a maintainer, I want this change confined to the `rename`
migration, so that sibling issues keep their own scope.

#### Acceptance Criteria

5.1 The change shall not modify the legacy `skills/kp-issue-rename/` directory.

5.2 The change shall not modify `config.yaml`, `AGENTS.md`,
`docs/skill-dependencies.md`, or `README.md`.
