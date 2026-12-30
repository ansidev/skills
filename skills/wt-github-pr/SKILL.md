---
name: wt-github-pr
description: Use this skill when a branch is ready to be published — it checks the `gh` prerequisite, validates the head and base branch inputs, gates an empty branch through `wt-commit`, syncs the current branch with the remote head branch, and opens a GitHub pull request non-interactively. Invoked as `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>`. Trigger whenever the user asks to sync a branch with a remote head branch, open a GitHub pull request, create a PR from the current branch, or publish a branch as a pull request.
license: MIT
---

# wt-github-pr

Publish the current branch as a GitHub pull request: check the `gh` prerequisite first, validate the head and base branch inputs, then sync the branch and open the pull request. The skill uses the `gh` CLI and supports GitHub hosting only.

## Prerequisite

The `gh` CLI (`https://cli.github.com/`) is required. Its availability check (`command -v gh`) is the first workflow step and always runs before argument validation and before every other step.

- `command -v gh` succeeds → continue to argument validation.
- `gh` is not available → report the problem, ask the user to install `gh` manually from `https://cli.github.com/`, and stop immediately. Run no other workflow step — no argument validation, no commit gate, no sync, and no pull request creation.

## Arguments

Invocation: `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>`

Both inputs are required:

- `--head-branch <head-branch>` (also `-h <head-branch>` and `--head-branch=<head-branch>`): the remote branch name of the pull request. The current local branch may differ from `head-branch`; whatever is checked out locally is published to the remote head branch.
- `--base-branch <base-branch>` (also `-b <base-branch>` and `--base-branch=<base-branch>`): the base branch of the pull request.
- Both flags accept the `--flag value` form and the `--flag=value` form.

Validation rules (applied in workflow step 2, after the `gh` check):

- Missing `--head-branch` or `--base-branch`, or a flag with no value (empty) → report the missing input with usage guidance (`/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>`) and abort without running any `git` or `gh` operation that changes state.
- `head-branch` equal to `base-branch` → report the conflict and stop before syncing or opening a pull request.
- Base-ref resolution: use the local `<base-branch>` when `git rev-parse --verify --quiet <base-branch>^{commit}` resolves, otherwise `origin/<base-branch>` when `git rev-parse --verify --quiet origin/<base-branch>^{commit}` resolves; if neither resolves → report it and stop before syncing or opening a pull request.

## Safety rules

These prohibitions apply to every step of this skill. No workflow step may present any prohibited command below as an allowed invocation.

- Never run a bare `git push --force` or `-f` (an unguarded force push), under any circumstance. The only force-shaped push this skill allows is `git push --force-with-lease origin HEAD:refs/heads/<head-branch>` on step 4's rebase path, and it is never the creation push.
- Never push to, or otherwise modify, the base branch (`<base-branch>`). The base branch is read-only for this skill: every push targets the remote head branch through `HEAD:refs/heads/<head-branch>`.
- Never run `git reset --hard`. On a fetch, rebase, or push failure, stop, show `git status`, and report the failing operation instead of resetting or aborting the rebase.
- Use the `gh` CLI only. Never invoke the `gh-axi` skill.
- GitHub hosting only: do not handle non-GitHub hosts such as GitLab or Bitbucket.
- Never perform automatic pull request review, merge, or issue linking.
- No edits to other local skills: never edit `wt-commit`, `wt-rebase`, or any other existing local skill. Sibling skill `wt-commit` is only invoked through the commit gate; it is never modified.

## Workflow

### 1. Check the `gh` prerequisite (always first)

```sh
command -v gh
```

- Available → continue to step 2.
- Not available → report that `gh` is required, ask the user to install `gh` manually from `https://cli.github.com/`, and stop immediately. Do not run step 2 or any later step: no argument validation, no commit gate, no sync, and no pull request.

### 2. Validate the arguments

Apply the validation rules in [Arguments](#arguments):

- Parse `--head-branch` / `-h` and `--base-branch` / `-b`, accepting `--flag value` and `--flag=value`. Remember that `head-branch` is the remote branch name and the current local branch may differ.
- Missing or empty `--head-branch` or `--base-branch` → report the missing input with the usage `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>` and abort before any state-changing `git` or `gh` operation.
- `head-branch` equal to `base-branch` → report the conflict and stop.
- Resolve the base ref: local `<base-branch>` if it resolves, else `origin/<base-branch>`; if neither resolves → report it and stop.

### 3. Commit gate

A commit belongs to the current local worktree when the current branch has at least one commit unique to it compared with the base branch. Define "no commit belongs to the worktree" as the commit count being `0`:

```sh
git rev-list --count <base-ref>..HEAD
git status --porcelain
```

Use the resolved `<base-ref>` from step 2. Evaluate the count and branch on it:

- **Count greater than 0** (commits are present in `<base-ref>..HEAD`) → skip the gate and continue to step 4. Do not ask the auto-commit question.
- **Count equal to 0 and `git status --porcelain` is empty** (clean worktree, nothing to commit) → report that the worktree has no commit and no uncommitted changes, and stop immediately without syncing or opening a pull request.
- **Count equal to 0 and `git status --porcelain` is non-empty** (uncommitted changes exist) → ask the user whether to commit the changes automatically, using exactly one `ask_user_question` question of type `radio`:

  ```json
  {
    "type": "radio",
    "question": "This branch has no commits compared with <base-branch> yet, but the worktree has uncommitted changes. Commit them automatically with `wt-commit`?",
    "options": ["Yes", "No"],
    "allowOther": false
  }
  ```

  - The question offers exactly two options, `"Yes"` and `"No"`, sets `allowOther: false`, and omits `default` (no default option). Ask it once.
  - **`"Yes"`** → invoke the sibling skill `wt-commit` to commit the worktree changes, then re-evaluate the commit gate as described under "After `wt-commit`" below.
  - **`"No"`, cancelled, unanswered, invalid, or failed question** → abort immediately with no side effects: no commit, no push, and no pull request. Report the outcome and stop; do not sync and do not ask again.

After `wt-commit`:

- **The `wt-commit` invocation fails** → report the failure and stop without syncing or opening a pull request.
- **Re-check: `git rev-list --count <base-ref>..HEAD` is still 0** (the count is still `0` after `wt-commit` returned) → report that no commit was created and stop without syncing or opening a pull request.
- **The re-check shows a count greater than 0** → continue to step 4.

### 4. Sync with the remote head branch

Probe the remote head branch first, then choose the integration and push path. `<head-branch>` is the remote branch name from step 2; the local branch may differ, so every push names the refspec explicitly as `HEAD:refs/heads/<head-branch>`.

```sh
# 4a. Probe the remote head branch
git ls-remote --heads origin <head-branch>
```

- **Output empty — the remote does not have `<head-branch>` → creation push.** Push the current branch's HEAD to the remote head branch, creating it:

  ```sh
  git push origin HEAD:refs/heads/<head-branch>
  ```

- **Output non-empty — the remote head branch exists → fetch, integrate, then push.** Fetch the remote head branch:

  ```sh
  git fetch origin <head-branch>
  ```

  Then test whether `origin/<head-branch>` is already an ancestor of `HEAD`:

  ```sh
  git merge-base --is-ancestor origin/<head-branch> HEAD
  ```

  - **Exit status 0** (`origin/<head-branch>` is already contained in `HEAD`, so the push fast-forwards) → plain push, with no history rewrite:

    ```sh
    git push origin HEAD:refs/heads/<head-branch>
    ```

  - **Non-zero exit status** (`HEAD` does not yet contain `origin/<head-branch>`) → rebase the current branch onto the remote head branch, then publish the rewritten history with a lease-guarded push:

    ```sh
    git rebase origin/<head-branch>
    git push --force-with-lease origin HEAD:refs/heads/<head-branch>
    ```

  The lease-guarded push (`--force-with-lease`) belongs to this rebase path only: it is never the creation push, and it never runs when `git merge-base --is-ancestor` already succeeded.

**Failure stop.** If the fetch, the rebase, or the push fails, stop and report the failing operation together with the repository state:

- **`git fetch origin <head-branch>` fails** → report the failing fetch, show `git status`, and stop without rebasing, pushing, or opening a pull request.
- **`git rebase origin/<head-branch>` conflicts or fails** → show `git status`, report the conflict and the repository state, and stop without aborting the conflicted rebase, without resetting the branch, without pushing, and without opening a pull request.
- **The push fails** → report the failing push and its error output, show `git status`, and stop without retrying, resetting, or opening a pull request.

In every failure case the sync step stops: show `git status`, report the failing operation, and stop without aborting a conflicted rebase, without resetting anything, and without opening a pull request.

### 5. Create the pull request

Derive the title and the body from the commits unique to the current branch compared with the base branch — the `<base-ref>..HEAD` range, using the `<base-ref>` resolved in step 2 — then open the pull request with `gh pr create`.

**Commit subjects.**

```sh
git log --format=%s <base-ref>..HEAD
```

**Title.** Follow Conventional Commits:

- **Exactly one commit in `<base-ref>..HEAD`** → use that single commit's subject as-is; do not rewrite, re-prefix, or reformat it.
- **Multiple commits in `<base-ref>..HEAD`** → synthesize a Conventional Commits title of the form `<type>(<scope>): <summary>` (for example `feat(wt-github-pr): open pull request non-interactively`), taking the dominant commit type and scope across the commit subjects and summarizing the change.

**Body.** Build a concise, consistent GitHub Markdown body from the branch's commits and the diff against the selected base branch. Include a clear summary and relevant change details. All claims must be grounded in the commits and diff against `<base-ref>`; derive them from commit subjects and the diff stat, using its changed-files summary as supporting detail:

```sh
git diff --stat <base-ref>..HEAD
```

Include verification information only when available evidence supports the named check and its result. Unrun checks must not be reported as passing. If the commits or diff provide little or unclear source material, use a minimal, usable description without fabricated claims or filler.

**Create the pull request non-interactively.** Pass every value explicitly and pipe the body through stdin with a heredoc so `gh` never opens an editor or prompts:

```sh
gh pr create --head <head-branch> --base <base-branch> --title "<title>" --body-file - <<'EOF'
<body>
EOF
```

**Non-interactive guarantee.** No workflow step may leave `gh` or `git` waiting on interactive input. `gh` is always invoked with explicit non-interactive arguments (`--head`, `--base`, `--title`, and `--body-file -`, with the body supplied through the stdin heredoc), so no prompt, editor, template chooser, or confirmation can appear.

**Report the URL.** When `gh pr create` succeeds, report the pull request URL printed by `gh`.

**Failure.** If `gh pr create` fails, report the error output verbatim and stop. Do not retry blindly — do not re-run `gh pr create` with the same or guessed arguments — and do not claim that the pull request was created.

**Base branch untouched.** The pull request is opened with `--head <head-branch> --base <base-branch>`, and no step pushes to or modifies `base-branch`.
