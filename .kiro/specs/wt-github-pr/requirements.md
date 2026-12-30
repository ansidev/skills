# wt-github-pr — Requirements

Source: Kanpal issue ASK-31. Format: EARS.

## User story

As an agent finishing work on a branch in a worktree, I need a `/wt-github-pr`
skill that checks the `gh` prerequisite, validates the head and base branch
inputs, gates an empty-branch worktree through `wt-commit`, syncs the current
branch with the remote head branch, and opens a GitHub pull request with a
derived title and description — so publishing a branch is one deterministic,
non-interactive step.

## Requirements

### 1. Skill identity, arguments, and input validation

1.1 The repository SHALL provide a local skill at `skills/wt-github-pr/SKILL.md` whose YAML frontmatter declares `name: wt-github-pr`, a `description` containing the invocation form `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>` and trigger signals for syncing a branch and opening a GitHub pull request, and `license: MIT`, using the same frontmatter keys in the same order as `wt-commit` and `wt-rebase`.

1.2 WHEN the skill parses its invocation, the `wt-github-pr` skill SHALL accept `--head-branch` (also `-h` and `--head-branch=<value>`) and `--base-branch` (also `-b` and `--base-branch=<value>`).

1.3 The skill SHALL document both inputs as required: `head-branch` is the remote branch name of the pull request and `base-branch` is the base branch of the pull request; the current local branch may differ from `head-branch`.

1.4 IF `--head-branch` is missing or has no value, or `--base-branch` is missing or has no value, THEN the skill SHALL report the missing input with usage guidance and abort without running any `git` or `gh` operation that changes state.

1.5 IF `head-branch` equals `base-branch`, THEN the skill SHALL report the conflict and stop before syncing or opening a pull request.

1.6 IF the provided `base-branch` does not resolve to a commit in the repository (locally or as a remote-tracking ref), THEN the skill SHALL report it and stop before syncing or opening a pull request.

### 2. `gh` CLI prerequisite

2.1 The skill SHALL document the `gh` CLI (`https://cli.github.com/`) as a required prerequisite.

2.2 WHEN the skill runs, the skill SHALL check for `gh` availability before validating inputs and before every other workflow step.

2.3 IF `gh` is not available, THEN the skill SHALL report the problem, ask the user to install `gh` manually, stop immediately, and run no other workflow step — no input validation, commit gate, sync, or pull request creation.

### 3. Commit-state gate

3.1 The skill SHALL treat "no commit belongs to the current local worktree" as the current branch having no commits unique to it compared with `base-branch`.

3.2 WHEN the current branch has no commits unique to it compared with `base-branch` and the worktree has no uncommitted changes, the skill SHALL report the issue and stop immediately without syncing or opening a pull request.

3.3 WHEN the current branch has no commits unique to it compared with `base-branch` and the worktree has uncommitted changes, the skill SHALL ask the user through one `ask_user_question` `radio` question offering exactly two options, `"Yes"` and `"No"`, with `allowOther` set to `false` and no default.

3.4 WHEN the user selects `"Yes"` in that question, the skill SHALL invoke the sibling skill `wt-commit` to commit the changes automatically and then continue to sync and open the pull request.

3.5 IF the user selects `"No"`, or the question is cancelled, unanswered, invalid, or fails, THEN the skill SHALL abort without side effects — no commit, no push, and no pull request.

3.6 WHEN the current branch has commits unique to it compared with `base-branch`, the skill SHALL skip the auto-commit question and proceed to sync.

3.7 IF invoking skill `wt-commit` fails or the worktree still has no commit unique to the current branch afterwards, THEN the skill SHALL report it and stop without syncing or opening a pull request.

### 4. Branch sync

4.1 IF the remote does not have the head branch, THEN the skill SHALL push the current branch's HEAD to the remote head branch, creating it.

4.2 WHEN the remote head branch exists, the skill SHALL fetch it, rebase the current branch onto the remote head branch, and then push the result to the remote head branch.

4.3 The skill SHALL use a plain push when the push fast-forwards the remote head branch, and SHALL use a lease-guarded force push (`--force-with-lease`) only when the rebase rewrote previously pushed history.

4.4 The skill SHALL NOT use an unguarded force push (`--force` or `-f`) under any circumstance.

4.5 IF the fetch, rebase, or push fails, THEN the skill SHALL stop, report the failing operation and the repository state, and SHALL NOT reset, force push, or open a pull request.

4.6 The skill SHALL NOT push to or modify `base-branch`.

### 5. Pull request creation

5.1 The skill SHALL open the pull request non-interactively with `gh pr create`, using the provided `head-branch` as the head and the provided `base-branch` as the base, and passing the title and body explicitly.

5.2 The skill SHALL derive the pull request title from the commits unique to the current branch compared with `base-branch`, preferring Conventional Commits form: a single commit's subject as-is, or a synthesized Conventional Commits title for multiple commits.

5.3 WHEN generating the pull request description, the skill SHALL use a concise, consistent GitHub Markdown structure with a clear summary and relevant change details, and SHALL include verification information only when supported by available evidence.

5.4 The skill SHALL NOT leave `gh` waiting on interactive input at any step.

5.5 WHEN the pull request is created, the skill SHALL report the resulting pull request URL.

5.6 IF `gh pr create` fails, THEN the skill SHALL report the error verbatim and SHALL NOT retry blindly or claim the pull request was created.

5.7 WHEN generating the pull request description, the skill SHALL ground every factual statement in the current branch's commits and the diff against the selected base branch.

5.8 WHEN reporting verification, the skill SHALL include only checks and results supported by available evidence, and SHALL NOT present unrun checks as passing.

5.9 IF the commits or diff provide little or unclear source material, the skill SHALL produce a usable minimal description without fabricated claims or filler.

5.10 The skill SHALL retain the existing head-branch and base-branch selection and non-interactive pull request creation behavior while generating the description.

### 6. Skill boundaries and safety

6.1 The skill SHALL invoke sibling skill `wt-commit` without modifying `wt-commit`, `wt-rebase`, or any other existing local skill.

6.2 The skill SHALL use the `gh` CLI and SHALL NOT use the `gh-axi` skill.

6.3 The skill SHALL support GitHub hosting only and SHALL NOT handle non-GitHub hosts such as GitLab or Bitbucket.

6.4 The skill SHALL NOT perform automatic pull request review, merge, or issue linking.

### 7. Registration, documentation, and tests

7.1 `config.yaml` SHALL register `wt-github-pr` in the local repository block (`repo: ./`) with `state: installed`, placed alphabetically between `wt-commit` and `wt-rebase`.

7.2 `docs/skill-dependencies.md` SHALL gain a dependency matrix row and one `### wt-github-pr` section listing `git` and `gh` as required CLI tools and `wt-commit` as a sibling skill, and SHALL update the local-skill count, the shared-binaries entries for `git` and `gh`, and the verification stamp so the document's declared parity contract holds.

7.3 The repository test suite SHALL cover the skill's presence, frontmatter, required inputs, the `gh` prerequisite stop rule, the missing-input abort rule, the commit-gate question shape, the sync and push rules, the non-interactive pull request creation rules, the pull request description structure, and evidence-grounding and fallback behavior for description claims.

7.4 The full Python test suite (`python3 -m unittest discover -s tests -p 'test_*.py'`) SHALL pass.

## Scope boundaries

- **In**: the new `skills/wt-github-pr/SKILL.md`, its `config.yaml` registration, its `docs/skill-dependencies.md` entries, and its tests.
- **Out**: behavior changes to existing local skills, `gh-axi`-based workflows, non-GitHub hosts, and automatic review, merge, or issue linking.
- **Adjacent**: `docs/specs/skill-dependencies/` owns the dependency-document contract; this work adds one conforming entry without changing that contract.
