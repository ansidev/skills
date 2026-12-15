# Requirements: retired-spec-dependency-cleanup

## Project Description

`spec-driven-development` is retired — `config.yaml` declares no repository that
publishes it, it is absent from both agent skill directories, and specification
work now happens during planning (`kp-issue-plan` runs `kiro-discovery` →
`kiro-spec-init` → `kiro-spec-requirements` → `kiro-spec-design` →
`kiro-spec-tasks`, and only moves an issue to `todo` after the specification is
approved).

Two repository files still describe it as mandatory. An agent following
`skills/kp-issue-start/SKILL.md` is told by Rule 11 that it must not return until
"all 3 phases" of that skill have run, and by Instructions steps 8–10 that it
must execute those phases before implementing; neither is possible, so a
compliant agent must stop or fake work it cannot do. A reader of
`docs/skill-dependencies.md` is told, across a matrix row, a §3 required bullet,
a setup line, a Known-gaps row, a dedicated "Dependency with no configured
source" section, and a troubleshooting entry, to install a skill that no
declared repository publishes.

What should change: both files must describe the workflow that actually exists —
`kp-issue-start` runs assign → worktree gate → skill selection → implement the
specification approved during `kp-issue-plan` through `kiro-impl` → validation →
commit → `in-review`
— while keeping an explicit stop when the expected specification is missing or
unapproved. `docs/skill-dependencies.md` must name `kiro-impl` as the only
required sibling skill for `kp-issue-start`, keep every remaining real Known gap,
and carry a refreshed verification stamp. Two adjacent defects found while grounding the issue are
included: the stale "Rule 22" citation in the `kp-issue-start` §3 section (the
worktree rule is Rule 8), and the issue's own stale paths, now corrected.

## Boundary Context

- **In scope**: `skills/kp-issue-start/SKILL.md` (Rule 11, the always-on bullet,
  the MANDATORY line, Instructions steps 8–10) and `docs/skill-dependencies.md`
  (matrix row, §3 `kp-issue-start` section, Known-gaps row, the dedicated
  retired-dependency subsection, the troubleshooting entry that names the retired
  skill, the stale rule citation, the verification stamp).
- **Out of scope**: historical spec artifacts under `docs/specs/`; restoring the
  retired skill or declaring a repository for it in `config.yaml`; dependency
  declarations of any other local skill; new lint, test, or CI enforcement; edits
  to `docs/host-runtime.md`, `README.md`, `AGENTS.md`, or any other
  `skills/**/SKILL.md`.
- **Adjacent expectations**: `kp-issue-plan` already performs discovery and
  spec generation and needs no change for this issue. `docs/host-runtime.md`
  remains the single source for the adapter contract that both edited files cite.
  The planning workflow's output layout (`docs/specs/<feature>/` with
  `spec.json` approvals) is consumed here, not redefined.

## Requirements

### Requirement 1: The start workflow names only skills the agent can load

**Objective:** As an agent running `kp-issue-start`, I want every skill it makes
mandatory to be loadable in this repository, so that following the skill to the
letter is possible.

#### Acceptance Criteria

1. The `kp-issue-start` skill shall not name `spec-driven-development` in any
   section, rule, or instruction step.
2. When the skill selection policy lists always-on skills, the `kp-issue-start`
   skill shall name only skills that are present in `skills/` or supplied by a
   repository declared in `config.yaml`.
3. When the skill states a mandatory ordering constraint, the `kp-issue-start`
   skill shall reference a step that exists inside the skill rather than a skill
   that cannot be loaded.

### Requirement 2: Implementation consumes the specification approved during planning

**Objective:** As a user who already paid for planning, I want the implementation
agent to build the specification I approved, so that planning work is not redone
or silently discarded.

#### Acceptance Criteria

1. When the workflow reaches implementation, the `kp-issue-start` skill shall
   direct the agent to the specification produced during planning under
   `docs/specs/<feature>/`.
2. When the agent locates the specification, the `kp-issue-start` skill shall
   require it to confirm that `spec.json` reports
   `approvals.requirements.approved`, `approvals.design.approved`, and
   `approvals.tasks.approved` as true before any implementation step.
3. If the specification directory is missing, the `kp-issue-start` skill shall
   stop and report the missing path instead of implementing without a
   specification.
4. If any approval flag is false, the `kp-issue-start` skill shall stop and
   report which phase is unapproved instead of implementing a partial
   specification.
5. The `kp-issue-start` skill shall require the agent to follow the approved
   `tasks.md` in its documented order, respecting the dependencies it declares.
6. Where a task in the approved specification turns out to be wrong or
   incomplete, the `kp-issue-start` skill shall require the agent to report the
   discrepancy before deviating from the approved specification.
7. The `kp-issue-start` skill shall require the implementation step itself to
   run through the `kiro-impl` skill loaded against that specification
   directory, and shall require the agent to stop and report rather than
   implement the tasks by hand when `kiro-impl` cannot be loaded.

### Requirement 3: Completion enforcement depends only on executable steps

**Objective:** As a reviewer, I want the skill's hard completion rule to be
satisfiable, so that an agent cannot use an impossible rule to justify stopping
early or to claim false completion.

#### Acceptance Criteria

1. The `kp-issue-start` completion rule shall require implementation of the
   approved specification, validation, a local commit, and a status change to
   `in-review`, stated in that order.
2. The `kp-issue-start` completion rule shall not reference a numbered phase of
   any skill.
3. When the agent stops before implementation, before validation, before the
   commit, or before the status change, the `kp-issue-start` skill shall treat
   the stop as a rule violation it must report.
4. The `kp-issue-start` skill shall retain its existing prohibitions: never
   closing the issue, never pushing, and never staging unrelated files.

### Requirement 4: The issue carries a pointer to the approved spec and a per-task log

**Objective:** As a user watching the issue, I want to see which specification is
being implemented and how far it has progressed, so that I can follow the work
without opening the repository.

#### Acceptance Criteria

1. Before the first implementation step, the `kp-issue-start` skill shall require
   the agent to post one comment on the issue that names the specification
   directory it is implementing and the approval state it verified.
2. When the agent finishes a task from the approved `tasks.md`, the
   `kp-issue-start` skill shall require the agent to append an implementation
   progress comment naming that task and its outcome.
3. The `kp-issue-start` skill shall record these comments as implementation
   notes, not as a substitute for the specification files under
   `docs/specs/<feature>/`.
4. The `kp-issue-start` skill shall require any issue comment it mandates to be
   posted through the `kanpal` MCP tools it already depends on.

### Requirement 5: The dependency reference describes `kp-issue-start` truthfully

**Objective:** As a reader deciding whether I can run `kp-issue-start`, I want its
dependency row and section to list only what it actually needs, so that I do not
chase a prerequisite that cannot be satisfied.

#### Acceptance Criteria

1. The `kp-issue-start` row of the summary matrix shall state `kiro-impl`
   (required) in the Sibling skills column.
2. The `kp-issue-start` section shall list `kanpal` (MCP server), `kiro-impl`,
   `bash`, `git`, `pi`, and the vendored `lib/host-runtime` adapter as its
   required prerequisites, and shall list nothing else as required.
3. The `kp-issue-start` section shall name `kiro-impl` as its only sibling skill
   and shall list no other sibling skill as required or optional.
4. The `kp-issue-start` section's setup paragraph shall not instruct the reader to
   declare a publishing repository for, install, or apply a retired skill.
5. The `kp-issue-start` section shall keep its existing host-runtime paragraph
   describing the adapter operations it calls and its stop conditions.

### Requirement 6: Retired-dependency claims leave the gap and troubleshooting records

**Objective:** As a maintainer, I want the document's gap and troubleshooting
records to contain only real, current problems, so that a reader trusts them.

#### Acceptance Criteria

1. The Known-gaps table shall not contain a row whose dependency is
   `spec-driven-development`.
2. The document shall not contain a subsection titled or scoped as a dependency
   with no configured source for `spec-driven-development`.
3. The troubleshooting entry for a named-but-unavailable skill shall not cite
   `spec-driven-development` as an example.
4. The Known-gaps table shall retain every other row it currently contains,
   including the five Superpowers requirements, `gh-axi`, the uninstalled local
   skills, and the `ad-review-pr` output-format defect.
5. The troubleshooting section shall retain its remaining entries, including the
   Kanpal authentication, `kb-okf` working directory, missing adapter, unresolved
   runtime, and zoxide import entries.
6. Where the troubleshooting resolution describes how to obtain a skill that no
   configured repository publishes, the document shall keep the general procedure
   and shall not name the retired skill as its example.

### Requirement 7: Rule citations in the reference resolve to existing rules

**Objective:** As a reader following a citation, I want the cited rule to exist,
so that I can verify the claim instead of wondering which version of the skill
the document describes.

#### Acceptance Criteria

1. The `kp-issue-start` section of the dependency document shall cite the actual
   rule number for the worktree enforcement rule (`Rule 8`).
2. The dependency document shall not cite a `kp-issue-start` rule number that does
   not exist in that skill.

### Requirement 8: The verification stamp reflects a real re-verification

**Objective:** As a reader, I want to know which repository state the document's
claims were checked against, so that I can judge whether they still hold.

#### Acceptance Criteria

1. The document shall state the commit and UTC date against which its inventory
   and dependency claims were verified after this change.
2. The stated verification date shall not precede the date on which the edited
   claims were checked.
3. The document shall continue to reproduce its inventory claim with `ls skills/`
   and shall continue to state that the inventory yields thirteen skill
   directories plus `lib/`.

### Requirement 9: Documentation-only change with traceable claims

**Objective:** As a maintainer, I want this correction to touch documentation
only, so that it can be reviewed cheaply and cannot change runtime behavior.

#### Acceptance Criteria

1. A repository-wide search for `spec-driven-development`, excluding `docs/specs/`
   and `.git/`, shall return no match after the change.
2. The change shall modify only `skills/kp-issue-start/SKILL.md` and
   `docs/skill-dependencies.md`, plus new files under
   `docs/specs/retired-spec-dependency-cleanup/`.
3. The change shall not modify `config.yaml`, any other `skills/**/SKILL.md`, any
   script under `skills/**/lib/` or `skills/**/scripts/`, or
   `docs/host-runtime.md`.
4. Every statement introduced by the change shall be traceable to the planning
   workflow's documented behavior or to a file in this repository; the change
   shall introduce no claim about a skill, repository, or tool that no source
   names.
5. The change shall not introduce a lint rule, a test, a CI job, or a frontmatter
   metadata requirement.
6. When the existing checks are run, `python3 -m unittest discover -s tests -p
   'test_*.py'` and `skill-manager-cli apply --dry-run` shall still pass.
