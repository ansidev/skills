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
