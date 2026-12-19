# Brief: wt-github-pr

## Problem

An agent that finishes work on a branch in a worktree still has to hand-roll the
"sync the branch and open the PR" step: fetch the remote head branch, decide how
to reconcile it, compose a Conventional Commits title and description, and call
`gh pr create`. The repository already ships `wt-commit` and `wt-rebase` for
local task finishing, but nothing covers publishing the branch as a GitHub pull
request. Without a dedicated skill, each agent session re-invents the command
order, forgets the `gh` prerequisite check, or opens an interactive PR prompt
that hangs.

## Current State

- `skills/` contains 13 local skills; `wt-commit` and `wt-rebase` handle commit
  and rebase work locally and never touch a remote.
- No local skill invokes `gh`; `ad-review-pr` only mentions the sibling `gh-axi`
  skill.
- `config.yaml` registers the local skills (`repo: ./`, `state: installed`),
  alphabetically.
- `docs/skill-dependencies.md` declares a parity contract: one matrix row and
  one `###` section per directory in `skills/`, plus a shared-binaries row.
- `tests/test_issue_skills.py` asserts skill behavior by calling shipped scripts
  or by static text checks on `SKILL.md`.

## Desired Outcome

A user can run:

```
/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>
```

and the agent, once the `gh` CLI and both inputs are present and the branch has
something to publish, syncs the current branch with the remote head branch and
opens a GitHub pull request against the base branch with a derived title and
description — non-interactively. Missing prerequisites, missing inputs, and an
empty worktree stop the workflow with an explicit report instead of pushing or
opening anything.

## Approach

Add a single new self-contained skill `skills/wt-github-pr/SKILL.md` (YAML
frontmatter `name`, `description` with trigger signals, `license: MIT`, matching
`wt-commit` and `wt-rebase`), registered in `config.yaml` and documented in
`docs/skill-dependencies.md`, with static-content tests added to the existing
skill test module.

Confirmed behavior decisions (from the ASK-31 drafting notes):

- **No commit belongs to the worktree** = the current branch has no commits
  unique to it compared with the base branch (`git rev-list --count
  <base-branch>..HEAD` is 0). With uncommitted changes present, the skill asks
  through `ask_user_question` (radio, exactly "Yes" and "No", `allowOther:
  false`, no default); "Yes" invokes skill `wt-commit` and continues, "No" aborts
  without side effects. With no uncommitted changes it reports and stops.
- **Head branch** is the remote branch name. The local branch may differ; the
  skill pushes `HEAD:refs/heads/<head-branch>`. If `head-branch` equals
  `base-branch`, stop and report.
- **Sync** when the remote head branch exists: fetch it, rebase the local branch
  onto `origin/<head-branch>`, then push. Fast-forward/no-rewrite pushes use a
  plain push; a rewritten history uses `--force-with-lease` only, never
  `--force`. If the remote head branch does not exist, plain push creates it.
- **PR auto-fill** derives the title from the branch commits versus the base
  branch (Conventional Commits style) and the body from the commit list plus a
  diffstat summary, then opens the PR non-interactively with
  `gh pr create --head <head-branch> --base <base-branch> --title ... --body
  ...`. Never an interactive prompt.

## Scope

- **In**: `skills/wt-github-pr/SKILL.md`; `config.yaml` registration; a row, a
  `### wt-github-pr` section and shared-binaries/parity updates in
  `docs/skill-dependencies.md`; tests covering the skill's presence, frontmatter,
  argument names, `gh` prerequisite stop, input validation, commit gate wording,
  sync/push commands, and PR creation.
- **Out**: changes to `wt-commit`, `wt-rebase`, or any other local skill; using
  the `gh-axi` skill instead of the `gh` CLI; non-GitHub hosts; automatic PR
  review, merge, or issue linking.

## Boundary Candidates

- Skill instruction surface (`skills/wt-github-pr/SKILL.md`): prerequisite
  checks, argument parsing, commit gate, sync, PR creation.
- Registration and documentation surface (`config.yaml`,
  `docs/skill-dependencies.md`).
- Test surface (`tests/test_issue_skills.py`).

## Out of Boundary

- Host-runtime adapter work (a `wt-*` skill has no vendored adapter).
- Installer behavior changes beyond the one `config.yaml` entry.
- Remote-host or auth flows (no interactive `gh auth login` automation).

## Upstream / Downstream

- **Upstream**: `gh` CLI, `git`, and sibling skill `wt-commit`.
- **Downstream**: agents invoking `/wt-github-pr` after finishing work in a
  worktree; future skills that publish or update pull requests may reuse the
  conventions established here.

## Existing Spec Touchpoints

- **Extends**: none.
- **Adjacent**: `docs/specs/skill-dependencies/` owns the dependency-document
  contract; this work adds one conforming entry rather than changing the
  contract. `wt-commit` behavior is referenced, not modified.

## Constraints

- Follow repository conventions: one directory per local skill, three
  frontmatter keys in order (`name`, `description`, `license`), no vendored
  `lib/host-runtime`, no `scripts/` unless this spec chooses to add one.
- `config.yaml` entries stay alphabetical.
- `docs/skill-dependencies.md` parity contract must hold (13 → 14 local skills,
  matching matrix row and heading, shared-binaries row, verification stamp).
- `python3 -m unittest discover -s tests -p 'test_*.py'` must pass.
- No `-y`/auto approval at any Kiro phase.
