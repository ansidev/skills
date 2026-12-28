# Brief: ASK-33

## Problem

The `kp-issue-*` skill family (`new`, `plan`, `start`, `finish`, `rename`)
carries duplicated host-runtime infrastructure in every skill directory:

- `skills/lib/host-runtime` and `skills/lib/host-runtime.sh` plus byte-identical
  copies in `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`, and
  `kp-issue-rename` (MD5 `13c57e4b…` / `aceea99b…` for all copies).
- Five `scripts/script.sh` wrappers with per-skill op allow-lists that drift
  independently (3 distinct bodies across 5 skills).
- `zx-import.sh` lives only in `kp-issue-plan/scripts/` even though it is
  worktree infrastructure shared by planning.

Every copy must be kept in sync by hand (`AGENTS.md` "update all copies
together"), there is no single entrypoint for the family, and adding a new
`kp-issue-<command>` copies the same files again.

## Current State

- No `skills/kp-issue/` directory exists; callers invoke
  `/kp-issue-plan`, `/kp-issue-start`, `/kp-issue-new`, `/kp-issue-finish`,
  `/kp-issue-rename` directly.
- `skills/lib/host-runtime` and `skills/lib/host-runtime.sh` exist as a de-facto
  shared copy, with the per-skill `lib/` copies alongside.
- `skills/kp-issue-plan/scripts/zx-import.sh` is the only copy of the zoxide
  importer.
- Tests fixture these paths: `tests/test_host_runtime.py` (vendored adapter and
  script wrapper checks), `tests/test_kp_issue_plan_zoxide.py` (zx-import
  path), and `tests/test_issue_skills.py` (per-skill `lib/` and `scripts/`
  assertions, e.g. `kp-issue-rename/lib/host-runtime`).

## Desired Outcome

- A single `skills/kp-issue/SKILL.md` dispatches `/kp-issue <command> ...` for
  `new`, `plan`, `start`, `finish`, `rename`, parses the first positional token
  as the command and the rest as that command's inputs, and rejects a missing
  or unknown command by listing the valid subcommands with no other side
  effects.
- Each supported subcommand resolves to exactly one canonical instruction set
  inside `skills/kp-issue/` (Approach A: the existing
  `skills/kp-issue-<command>/SKILL.md` stays the canonical instruction file).
- Shared runtime assets live once under `skills/kp-issue/`:
  `lib/host-runtime`, `lib/host-runtime.sh`, `lib/workspace-id-for-path.sh`,
  `scripts/script.sh`, `scripts/zx-import.sh`; per-skill copies
  (`skills/kp-issue-*/lib/host-runtime.sh`, `lib/host-runtime`,
  `scripts/script.sh`) and the obsolete `skills/lib/` are removed.
- Path references in the kept `kp-issue-<command>/SKILL.md` files, docs, and
  tests point at the consolidated location so no skill references a removed
  copy.
- `python3 -m unittest discover -s tests -p 'test_*.py'` stays green after the
  path fixture updates.

## Approach

Chosen — **Approach A: dispatcher-only `kp-issue` skill with consolidated
runtime assets.**

- `skills/kp-issue/SKILL.md` parses `<command>` and routes to the existing
  `skills/kp-issue-<command>/SKILL.md` as the one canonical instruction set,
  passing the remaining tokens as inputs. No instruction Markdown is duplicated
  or moved.
- Move `host-runtime`, `host-runtime.sh`, `workspace-id-for-path.sh`,
  `script.sh`, and `zx-import.sh` under `skills/kp-issue/{lib,scripts}/`,
  delete the per-skill copies and `skills/lib/`, and update every path
  reference (skill prose, `AGENTS.md`, `docs/host-runtime.md`, tests).
- Update the named test fixtures plus `tests/test_issue_skills.py` path
  assertions so the suite reflects one canonical location.

Rejected — **Approach B**: move subcommand instructions into
`skills/kp-issue/commands/<command>.md` and reduce `kp-issue-<command>` to thin
pointers. Larger diff, rewrites five instruction files that are explicitly
kept for now, and duplicates routing concerns.

Rejected — **Approach C**: keep instructions in the `kp-issue-<command>` files
but invert delegation so each becomes a forwarder to `/kp-issue <command>`.
Circular routing risk and no benefit over A while the old dirs remain.

Open question for design: a single `scripts/script.sh` must serve every
subcommand although today's wrappers expose different op allow-lists — decide
between a union allow-list, per-command op dispatch, or dropping the wrapper
once consumers point at `lib/host-runtime`.

## Scope

- **In**:
  - New `skills/kp-issue/SKILL.md` with dispatch contract and error behavior.
  - `skills/kp-issue/lib/` (`host-runtime`, `host-runtime.sh`,
    `workspace-id-for-path.sh`) and `skills/kp-issue/scripts/`
    (`script.sh`, `zx-import.sh`).
  - Removal of `skills/kp-issue-*/lib/host-runtime*`,
    `skills/kp-issue-*/scripts/script.sh`, and `skills/lib/`.
  - Path reference updates in kept `skills/kp-issue-*/SKILL.md` files,
    `AGENTS.md`, `docs/host-runtime.md`, and affected tests.
  - `.kiro/specs/ASK-33/` (this brief and generated spec documents).
- **Out**:
  - Removing or rewriting the `skills/kp-issue-<command>/` skill directories.
  - Changing host-runtime adapter behavior or adding operations.
  - `config.yaml` installation changes beyond what broken paths require.

## Boundary Candidates

- Dispatch skill contract (`skills/kp-issue/SKILL.md` parsing, supported
  commands, error output, no side effects on bad input).
- Asset consolidation (move to one location, delete duplicates, `skills/lib/`
  retirement).
- Reference migration (skill prose, docs, tests) so nothing points at removed
  files.

## Out of Boundary

- Deleting the legacy per-command skill directories.
- Host-runtime feature work, new subcommands for `kp-issue`, or Kanpal
  workflow changes.
- Rewriting `kp-issue-*` instruction semantics beyond path references.

## Upstream / Downstream

- **Upstream**: `skills/kp-issue-{new,plan,start,finish,rename}/SKILL.md`,
  `skills/lib/host-runtime*`, `skills/kp-issue-plan/scripts/zx-import.sh`,
  `AGENTS.md` vendoring convention, `docs/host-runtime.md`.
- **Downstream**: future removal/thinning of the legacy per-command skill
  directories and any new `kp-issue` subcommand.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/ASK-30/` (`kp-issue-rename` introduced one of the
  duplicated adapter copies), `docs/specs/issue-planning-recursion/` (adapter
  copy parity tests), `docs/specs/skill-dependencies/` (documents each skill's
  dependencies). No existing spec is rewritten.

## Constraints

- No instruction duplication: each subcommand maps to one canonical
  instruction set.
- Preserve existing skill frontmatter keys and Markdown style.
- `AGENTS.md` currently says each skill vendors its own `lib/` copy; the brief
  direction changes that convention and the update must be reflected there.
- Spec folder is `.kiro/specs/ASK-33/`.
