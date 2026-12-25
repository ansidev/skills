# Requirements: ASK-37

## Project Description

The five legacy `kp-issue-<command>` skills still duplicate the canonical
`kp-issue` implementation. Each legacy `SKILL.md` carries a near-copy of its
workflow body, four legacy directories ship hand-synced `lib/host-runtime*`
copies, and five ship their own `scripts/script.sh`. Keep the legacy skills
present and invocable until the user removes them, but reduce each to a thin
compatibility entry point that preserves its frontmatter and redirects to the
canonical `/kp-issue <command>` workflow, remove all legacy `lib/` and
`scripts/` directories, and update tests that fixture those removed copies so
nothing depends on a legacy directory.

## Boundary Context

- **In scope**: the five `skills/kp-issue-<command>/SKILL.md` files, removal of
  their `lib/` and `scripts/` directories, and the tests that fixture or assert
  those legacy assets.
- **Out of scope**: `config.yaml` entries, deleting legacy skill directories,
  canonical `skills/kp-issue/` workflows and bundled assets, `docs/`
  (`AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`,
  `README.md`), and historical `docs/specs/` records.
- **Adjacent expectations**: legacy invocations remain resolvable; canonical
  `skills/kp-issue/commands/<command>.md` stays the single source of workflow
  instructions; no workflow semantics, gates, or stop conditions change;
  deleting a legacy directory later must not affect `kp-issue`.

## Requirements

### Requirement 1: Legacy skills remain present and recognizable

**Objective:** As an operator who still invokes a legacy
`kp-issue-<command>` skill, I want the skill to remain present and recognizable,
so that existing invocations resolve until the user removes the legacy entry.

#### Acceptance Criteria

1.1 Each of `skills/kp-issue-new/`, `skills/kp-issue-plan/`,
`skills/kp-issue-start/`, `skills/kp-issue-finish/`, and
`skills/kp-issue-rename/` shall remain present and shall contain a readable
`SKILL.md`.

1.2 Each legacy `SKILL.md` shall preserve its existing frontmatter `name`,
`description`, `license`, and `metadata` entries unchanged.

1.3 The legacy skill names `kp-issue-new`, `kp-issue-plan`, `kp-issue-start`,
`kp-issue-finish`, and `kp-issue-rename` shall remain listed in `config.yaml`
with `state: installed`.

### Requirement 2: Thin compatibility redirect

**Objective:** As an agent invoked through a legacy skill name, I want a short
redirect to the canonical workflow, so that I follow the single maintained
instruction set instead of a stale copy.

#### Acceptance Criteria

2.1 Each legacy `SKILL.md` body shall be a short compatibility redirect that
names the corresponding `/kp-issue <command>` invocation and points to the
canonical instructions at `skills/kp-issue/commands/<command>.md`.

2.2 When the legacy skill is invoked with remaining tokens, the redirect shall
instruct the agent to forward those tokens unchanged, in the same order, to
`/kp-issue <command>`.

2.3 Each legacy `SKILL.md` body shall contain no copied workflow instructions:
it shall not restate the canonical workflow's arguments, rules, preconditions,
steps, templates, or stop conditions.

2.4 Each legacy `SKILL.md` body shall not direct the agent to any `lib/` or
`scripts/` asset under a legacy skill directory.

### Requirement 3: Duplicated runtime assets removed

**Objective:** As a maintainer, I want the legacy skill directories to carry no
runtime or script implementations, so that `skills/kp-issue/` is the only copy
that can drift or be mistaken for a dependency.

#### Acceptance Criteria

3.1 No `skills/kp-issue-<command>/` directory shall contain a `lib/` or
`scripts/` directory, nor any copy of `host-runtime`, `host-runtime.sh`,
`workspace-id-for-path.sh`, `script.sh`, or `zx-import.sh`.

3.2 The canonical assets under `skills/kp-issue/lib/` and
`skills/kp-issue/scripts/` shall remain present and unchanged by this work.

3.3 The `kp-issue` skill, its command files, and its bundled scripts shall not
read or execute any path under a legacy `skills/kp-issue-<command>/` directory.

3.4 Deleting any one legacy skill directory shall leave `skills/kp-issue/`
complete and its dispatchable commands unaffected.

### Requirement 4: Repository wiring and documentation boundary

**Objective:** As a maintainer coordinating sibling issues, I want this change
confined to legacy entry points and their test fixtures, so that documentation
and configuration updates proceed under their own scope.

#### Acceptance Criteria

4.1 The change shall leave `config.yaml` unmodified.

4.2 The change shall leave `AGENTS.md`, `docs/host-runtime.md`,
`docs/skill-dependencies.md`, `README.md`, and historical `docs/specs/` records
unmodified.

4.3 The change shall leave `skills/kp-issue/SKILL.md`,
`skills/kp-issue/commands/`, and `skills/kp-issue/{lib,scripts}/` unmodified.

4.4 The change shall not remove any legacy `skills/kp-issue-<command>/`
directory.

### Requirement 5: Tests verify the compatibility contract

**Objective:** As a maintainer, I want the test suite to enforce the thin
redirect and the absence of legacy assets, so that duplication cannot
reintroduce itself unnoticed.

#### Acceptance Criteria

5.1 The test suite shall assert that each legacy `SKILL.md` preserves its
frontmatter and redirects to its canonical `/kp-issue <command>` invocation.

5.2 The test suite shall assert that no legacy skill directory contains `lib/`
or `scripts/` assets.

5.3 No test shall require a removed legacy `lib/` or `scripts/` file to exist;
tests exercising the adapter or script wrapper shall use the bundled
`skills/kp-issue/` assets.

5.4 When `python3 -m unittest discover -s tests -p 'test_*.py'` runs after the
change, the suite shall pass.

5.5 When the `skills/kp-issue/` directory is exercised with all legacy
`kp-issue-<command>` directories absent, the canonical dispatch and bundled
assets shall still work.
