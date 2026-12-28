# Requirements: ASK-33

## Project Description

The `kp-issue-*` skill family (`new`, `plan`, `start`, `finish`, `rename`)
duplicates host-runtime infrastructure in every skill directory:
`skills/lib/host-runtime` and `skills/lib/host-runtime.sh` exist alongside
byte-identical copies in `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`,
and `kp-issue-rename`; five `scripts/script.sh` wrappers with drifting
per-skill op allow-lists live in the skill folders; and `zx-import.sh` lives
only in `kp-issue-plan/scripts/`. There is no single entrypoint for the family,
and every copy must be kept in sync by hand.

Introduce a single `kp-issue` skill that dispatches subcommands
(`/kp-issue <command> <inputs>`) and owns the only shared `lib/` and `scripts/`
folders for the kp-issue family, so `kp-issue-<command>` skills stop carrying
duplicated host-runtime code and script wrappers.

## Boundary Context

- **In scope**: the new `kp-issue` dispatch skill; one shared `lib/` and
  `scripts/` location under `skills/kp-issue/`; removal of duplicated
  per-skill copies and the obsolete `skills/lib/`; path reference migration in
  kept `kp-issue-<command>` skills, `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`; registration of `kp-issue` in `config.yaml`;
  test fixture updates.
- **Out of scope**: removing or rewriting the `kp-issue-<command>` skill
  directories; changing host-runtime adapter operations or behavior; changing
  the workflow semantics of any subcommand beyond path references.
- **Adjacent expectations**: `kp-issue-<command>/SKILL.md` remains the single
  canonical instruction set for its subcommand (nothing duplicated or moved);
  existing `kp-issue-<command>` invocations keep working; the repository test
  suite stays green.

## Requirements

### Requirement 1: Single subcommand dispatch entrypoint

**Objective:** As an operator of the kp-issue skill family, I want one
`/kp-issue <command> <inputs>` entrypoint that routes to the right workflow, so
that I do not have to remember five separate skill entrypoints.

#### Acceptance Criteria

1.1 WHEN the operator invokes `/kp-issue` with a supported command followed by
inputs, the `kp-issue` skill shall parse the first positional token as the
command and pass the remaining tokens unchanged as that command's inputs.

1.2 The `kp-issue` skill shall support exactly these commands: `new`, `plan`,
`start`, `finish`, `rename`.

1.3 WHEN the operator invokes `/kp-issue` with no command, the `kp-issue` skill
shall report the list of supported commands and stop without taking any other
action.

1.4 WHEN the operator invokes `/kp-issue` with an unrecognized command, the
`kp-issue` skill shall report the list of supported commands and stop without
taking any other action.

1.5 The `kp-issue` skill shall expose valid skill frontmatter consistent with
the repository's existing skill conventions.

### Requirement 2: One canonical instruction set per subcommand

**Objective:** As a maintainer, I want each subcommand to resolve to a single
instruction set, so that two copies of the same workflow can never drift apart.

#### Acceptance Criteria

2.1 The `kp-issue` skill shall resolve each supported command to exactly one
canonical instruction set.

2.2 The `kp-issue` skill shall not duplicate subcommand workflow instructions
inside its own skill directory; the canonical instruction set for each command
remains the existing `skills/kp-issue-<command>/SKILL.md`.

2.3 The kept `skills/kp-issue-<command>/` skill directories shall remain
present and invokable on their own, with their existing frontmatter keys
preserved.

### Requirement 3: Single shared runtime asset location

**Objective:** As a maintainer, I want the host-runtime code and shared scripts
in one place, so that there is only one copy to update.

#### Acceptance Criteria

3.1 The host-runtime adapter implementation shall exist in exactly one location
under `skills/kp-issue/lib/` (`host-runtime` and `host-runtime.sh`).

3.2 No host-runtime adapter copies shall remain under any
`skills/kp-issue-*/lib/` directory or under `skills/lib/`, and the obsolete
`skills/lib/` directory shall be removed once empty.

3.3 The `workspace-id-for-path.sh` helper shall be available from the shared
`skills/kp-issue/lib/` location.

3.4 The zoxide import script `zx-import.sh` shall exist only under
`skills/kp-issue/scripts/`.

3.5 A shared host-runtime wrapper script shall exist under
`skills/kp-issue/scripts/`, and it shall accept every host operation that any
removed per-skill wrapper previously accepted, so no skill loses an operation.

### Requirement 4: Reference integrity after consolidation

**Objective:** As an operator, I want kept skills and documentation to point at
the consolidated paths, so that no workflow breaks on a missing file.

#### Acceptance Criteria

4.1 WHEN a kept `kp-issue-<command>` skill references a shared runtime or
script asset, the reference shall point to its consolidated location under
`skills/kp-issue/`.

4.2 The documentation that describes the shared adapter and skill dependencies
(`AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`) shall name
the consolidated location and shall not reference removed copies.

4.3 The `config.yaml` skill configuration shall include the new `kp-issue`
skill alongside the existing `kp-issue-*` entries.

4.4 No active repository file — under `skills/`, `tests/`, `AGENTS.md`,
`docs/host-runtime.md`, `docs/skill-dependencies.md`, or `config.yaml` — shall
reference a removed duplicate path (`skills/lib/`, `skills/kp-issue-*/lib/`, or
`skills/kp-issue-*/scripts/`). Historical specs under `docs/specs/` are records
and are excluded.

### Requirement 5: Test suite reflects the consolidated layout

**Objective:** As a maintainer, I want the tests to verify the new single
location, so that a regression that reintroduces a duplicate copy is caught.

#### Acceptance Criteria

5.1 The tests that fixture the moved runtime and script paths
(`tests/test_host_runtime.py`, `tests/test_kp_issue_plan_zoxide.py`, and
`tests/test_issue_skills.py`) shall reference the consolidated paths under
`skills/kp-issue/`.

5.2 The full repository test suite (`python3 -m unittest discover -s tests -p
'test_*.py'`) shall pass after the path updates.

5.3 The tests shall assert that the host-runtime adapter and `zx-import.sh`
exist at the consolidated paths and are absent from the removed per-skill
locations.

## Revision (2026-12-24)

Post-review direction change:

- The `kp-issue` skill is fully self-contained: its routing maps each command to
  internal instruction files under `skills/kp-issue/commands/<command>.md`
  (copies of the legacy workflows) and references no other skill files.
- Legacy `kp-issue-*` skills (including their vendored `lib/`/`scripts/` copies)
  and `skills/lib/` are not modified or removed in this branch; duplication is
  accepted because they will be removed manually later.
- Requirements 2.2/2.3 and 4.x are satisfied in this revised form: the
  canonical instructions for `/kp-issue` live inside `skills/kp-issue/commands/`
  while the legacy skills remain independent.
