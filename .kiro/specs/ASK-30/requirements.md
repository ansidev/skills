# Requirements: ASK-30

## Project Description

When a Kanpal issue key changes (for example ASK-7 → ASK-28 after a project-wide
renumbering), local artifacts keyed by the old key go stale: the git branch, the
git worktree directory, the Herdr workspace label and its linked `checkout_path`,
the spec folder under `docs/specs/`, and tracked in-repo references. Today the
propagation is done by hand, ad hoc, and each rename has traps:

- `git worktree move` + `git branch -m` leave Herdr workspaces pointing at the
  old checkout path; `herdr workspace rename` changes only the label.
- Re-opening the moved worktree with `herdr worktree open` creates a **new**
  workspace; the old workspace's panes must be moved into it and the leftover
  stub tab/workspace cleaned up.
- Feature-named spec folders (`docs/specs/<feature>/`) must be renamed to the
  current `ASK-<N>` convention with `spec.json` name, doc titles, and internal
  path references updated, while historical claims name the branch/issue
  without rewriting history.
- Commit subjects and other, older ASK-N keys elsewhere in the repo are
  historical and out of scope.

An operator running a key rename needs one skill, `kp-issue-rename`, invoked as
`/kp-issue-rename --from <old-key> --to <new-key>`, that verifies the rename
before touching anything and then propagates it across git, Herdr, the spec
folder, and tracked references through the vendored `lib/host-runtime` adapter,
so no manual git or Herdr commands are needed.

## Boundary Context

- **In scope**: the new `kp-issue-rename` skill and its vendored adapter copy;
  rename-capable host-runtime operations and their synced copies; the spec
  folder rename and content refresh; the git-grep reference sweep; registration
  and documentation (`config.yaml`, `docs/skill-dependencies.md`,
  `docs/host-runtime.md`); regression tests.
- **Out of scope**: rewriting commit messages or git history; renumbering other
  stale keys repo-wide; editing Kanpal issue descriptions unless the operator
  asks; changing the behavior of `kp-issue-plan`, `kp-issue-start`,
  `kp-issue-new`, or `kp-issue-finish` (only their vendored adapter copies are
  synced).
- **Adjacent expectations**: the host-runtime adapter contract stays the single
  integration boundary and `runtime: "unknown"` stays a stop condition; the
  dependency document keeps stating the inventory that `ls skills/` reproduces;
  existing specs under `docs/specs/` other than the renamed one are untouched.

## Requirements

### Requirement 1: Invocation verifies the rename before mutating anything

**Objective:** As an operator running a key rename, I want the skill to check
the new key against Kanpal and the local artifacts first, so that a mistaken key
never half-renames my work.

#### Acceptance Criteria

1.1 WHEN the operator invokes `/kp-issue-rename --from <old-key> --to <new-key>`,
the skill shall parse both keys from the invocation and shall stop with a report
when either is missing, without asking for the key by guessing.

1.2 WHEN the new key is supplied, the `kp-issue-rename` skill shall verify it
with `kanpal_get_issue` before any mutation, and shall stop without changing any
artifact when the new key does not exist.

1.3 WHEN the new key exists in Kanpal, the skill shall confirm that local
artifacts for the old key exist (a worktree on branch `<old-key>`, a branch
`<old-key>`, or a spec folder located for the old key), and shall stop without
changing anything when Kanpal and the local artifacts disagree.

1.4 While verification has not passed, the skill shall not rename, move, or
modify any branch, worktree, workspace, spec file, or tracked reference.

### Requirement 2: Host lifecycle operations stay behind the adapter boundary

**Objective:** As a maintainer, I want every host operation to go through the
vendored adapter, so the skill never depends on a specific host CLI and the
`unknown` runtime keeps stopping the workflow.

#### Acceptance Criteria

2.1 The `kp-issue-rename` skill shall route every host lifecycle operation
(runtime detection, lookups, rename, workspace read, and cleanup) through the
vendored `lib/host-runtime` adapter, and shall not call `herdr` or `hc`
directly.

2.2 The adapter shall expose rename-capable operations — a worktree rename and
workspace read/rename — whose contract is documented in `docs/host-runtime.md`
with its operation mapping, capabilities matrix, and error codes.

2.3 IF the runtime is `unknown` or detection fails, THEN the skill shall stop
and report the adapter's error envelope without changing any artifact.

2.4 WHERE the runtime is `outside`, the adapter shall perform the worktree and
branch rename with plain git and shall report that no managed host workspace
exists, rather than failing.

2.5 IF a host rename operation cannot be completed on the detected runtime, THEN
the adapter shall return a typed error envelope and the skill shall stop and
report it without claiming completion.

### Requirement 3: Branch, worktree, and host workspace end on the new key

**Objective:** As an operator, I want the git and Herdr artifacts to point at
`<new-key>` after the skill finishes, so I can keep working in the same session
without manual repair.

#### Acceptance Criteria

3.1 WHEN verification passes, the skill shall rename branch `<old-key>` to
`<new-key>` and move the issue worktree directory to the `<new-key>` path
convention while keeping the worktree checked out on `<new-key>`.

3.2 WHERE the runtime is `herdr-tui`, the skill shall leave exactly one Herdr
workspace for the renamed worktree whose label is `<new-key>` and whose linked
`checkout_path` is the moved worktree path.

3.3 WHEN the pre-rename workspace contained panes, the skill shall preserve
those panes in the renamed workspace before closing the stale workspace.

3.4 The skill shall remove the leftover stub tab or workspace left behind by
re-opening the moved worktree, and shall leave no workspace pointing at the old
checkout path.

3.5 The skill shall not create a second branch, second worktree, or duplicate
workspace to achieve the rename.

### Requirement 4: Spec folder and spec documents follow the new key

**Objective:** As a reader, I want the specification to live under the current
`ASK-<N>` convention with accurate metadata, so I can find and trust it.

#### Acceptance Criteria

4.1 WHEN `docs/specs/<old-key>/` exists, the skill shall rename it to
`docs/specs/<new-key>/`.

4.2 WHEN `docs/specs/<old-key>/` does not exist, the skill shall locate the
feature-named spec folder for the old key by scanning `docs/specs/*/`, shall
accept an explicit `--spec <folder>` override, and shall stop and ask the
operator when zero or more than one folder matches.

4.3 WHEN the spec folder is renamed, the skill shall update `spec.json` `name` to
`<new-key>`.

4.4 The skill shall update spec document titles and internal path references
that name `<old-key>` as the issue key, branch, worktree, or spec path, and
shall not alter unrelated historical facts such as commit SHAs, dates, or
narrative claims.

4.5 The skill shall not rename a spec folder that belongs to a different issue
key.

### Requirement 5: Tracked old-key references are updated, history is not

**Objective:** As a reviewer, I want the repository to reference only the new
key after the rename, without rewritten history or unrelated churn.

#### Acceptance Criteria

5.1 WHEN the branch, worktree, workspace, and spec folder are renamed, the skill
shall update tracked occurrences of `<old-key>` in the worktree through a
git-grep driven sweep.

5.2 The skill shall not rewrite commit messages or git history.

5.3 The skill shall not renumber other stale keys repo-wide; only references to
`<old-key>` of the renamed issue are updated.

5.4 The skill shall not edit Kanpal issue descriptions unless the operator asks.

5.5 WHEN the sweep finishes, the skill shall run a `git grep` for `<old-key>`,
report zero tracked occurrences, or list every remaining occurrence with the
reason it was preserved.

### Requirement 6: The skill is complete, registered, and documented

**Objective:** As a consumer of this repository, I want the new skill to be
installable and discoverable like its siblings.

#### Acceptance Criteria

6.1 The repository shall contain `skills/kp-issue-rename/SKILL.md` with the
existing `kp-issue-*` frontmatter, argument parsing, rules, workflow, and a
fresh-evidence verification checklist.

6.2 The skill directory shall ship its own vendored copy of the adapter
(`lib/host-runtime` and `lib/host-runtime.sh`), and the skill shall stop and
report when that adapter is missing.

6.3 `config.yaml` shall register `kp-issue-rename` under the local provider.

6.4 `docs/skill-dependencies.md` shall contain a summary matrix row, a per-skill
heading `### kp-issue-rename`, the refreshed inventory count that `ls skills/`
reproduces, and a refreshed verification stamp naming the commit and UTC date.

6.5 `docs/host-runtime.md` shall document the rename-capable operations, their
runtime capabilities, and any new error codes.

6.6 The shared adapter and every vendored copy in dependent skills shall be
synced together, each defining the same helpers.

### Requirement 7: Fresh evidence proves the rename and the change

**Objective:** As an operator and reviewer, I want the skill and the repository
to prove completion with fresh evidence instead of assertions.

#### Acceptance Criteria

7.1 WHEN the rename completes, the skill shall verify with fresh evidence: a
`git grep` for `<old-key>` finds no tracked occurrence, `git worktree list`
shows the moved worktree on branch `<new-key>`, and the adapter's workspace read
reports the new label and the moved `checkout_path`.

7.2 IF any verification check fails, THEN the skill shall report the failing
check and shall not claim the rename is complete.

7.3 The repository shall include tests covering the adapter rename operations
(stubbed host binaries with call-log assertions) and the skill behavior and
script wrapper, following the existing unittest conventions.

7.4 WHEN the change is finished, `python3 -m unittest discover -s tests -p
'test_*.py'` and `skill-manager-cli apply --dry-run` shall pass.

7.5 The skill shall include the repository test command in its final
verification step.
