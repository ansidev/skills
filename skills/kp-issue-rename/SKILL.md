---
name: kp-issue-rename
description: Use this skill to rename a kanpal issue key from an old key to a new key, updating the git branch, worktree, host workspace, specification folder, and tracked references. When the user asks to rename an issue key, change an issue identifier, or move an issue from one key to another, this skill will be activated.
license: MIT
---

# kp-issue-rename

## When to use

Use this skill only when the user explicitly asks to rename an existing kanpal issue key, for example from `ASK-12` to `ASK-30`. The skill renames the artifacts that already exist for the old key — branch, worktree, host workspace, specification folder, and tracked references — and never creates a second branch, worktree, or workspace. It is the single place where an issue key may be changed; normal issue work stays in `kp-issue-start` and issue closeout stays in `kp-issue-finish`.

## Arguments

Invocation: `/kp-issue-rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`

| Argument | Required | Value                                                                        |
| -------- | -------- | ---------------------------------------------------------------------------- |
| `--from` | always   | `<old-key>`, the existing issue key to rename, e.g. `ASK-12`                  |
| `--to`   | always   | `<new-key>`, the target issue key that already exists in Kanpal, e.g. `ASK-30`|
| `--spec` | optional | `<folder>`, an explicit specification folder path that overrides detection    |
| `--repo` | optional | `<main-checkout>`, the absolute path of the main repository checkout          |

Parsing rules:

- Parse `<old-key>` from the token after `--from` and `<new-key>` from the token after `--to`. Arguments may appear in any order.
- `--from` and `--to` are required. When either key is missing or has no value, stop immediately with a report naming the missing argument; NEVER guess, infer, or recycle a key from the current directory, branch, or any other issue.
- When `--from` and `--to` are the same key, stop with a report; nothing is renamed.
- `--spec <folder>` overrides feature-named specification folder detection. The supplied folder is only used when it exists and is the specification of `<old-key>`; otherwise the run stops and asks the operator.
- `--repo <path>` names the main checkout. When `--repo` is omitted, resolve the main checkout from the git common directory (`git rev-parse --path-format=absolute --git-common-dir`, whose parent is the main checkout). Every git and adapter call in this skill uses that absolute path; never rely on the current directory after the worktree moves.
- Before any host lifecycle operation, resolve `<skill-directory>` as the absolute directory of this skill (the parent of `lib/`) and `<main-checkout>` from `--repo` or the git common directory. Both stay fixed for the whole run.

## Rules

1. Verify before mutating (HARD RULE): `kanpal_get_issue` MUST find `<new-key>` and the local `<old-key>` artifacts MUST exist (a worktree on branch `<old-key>`, a branch `<old-key>`, or a specification folder located for `<old-key>`, per `## Pre-flight verification`). Any mismatch between Kanpal and the local artifacts, or any failed check, is a stop condition: stop with a report and zero changes to any branch, worktree, workspace, specification file, or tracked reference.
2. Adapter-only host operations (HARD RULE): EVERY host lifecycle operation — runtime detection, lookups, rename, workspace read, and cleanup — MUST go through `bash <skill-directory>/lib/host-runtime <operation> ...` and its normalized JSON envelope; never call `herdr`/`hc` directly (NEVER invoke the host binaries themselves), and never improvise a host command path; the prohibition is absolute. The adapter is vendored inside this skill at `lib/`, so the installed skill directory is self-contained. When the adapter file is missing, or the adapter reports `runtime: "unknown"` or a detection failure (`DETECT_FAILED`), stop immediately and report the missing adapter or the adapter's error envelope without changing any artifact. On `runtime: "outside"`, report the adapter's `host_relink:"unsupported"` result rather than treating it as a failure.
3. Never create a second branch, worktree, or workspace to achieve the rename: the skill renames the existing artifacts in place, so it must never create a second branch, worktree, or workspace. NEVER overwrite an existing `<new-key>` branch, an existing `<new-key>` worktree path, an existing `docs/specs/<new-key>` folder, or an existing host workspace; a conflict is a stop condition reported before any mutation.
4. Non-goals: the non-goals of this skill are explicit — NEVER rewrite commit messages or git history; NEVER renumber other stale issue keys repo-wide (only references to `<old-key>` of this renamed issue are updated); NEVER edit Kanpal issue descriptions unless the operator explicitly asks for that edit.
5. Fresh evidence only: every claim in the final report MUST come from a command run during the current invocation. A failed verification check is reported as a failed check with its output, and completion is NEVER claimed while any check fails.
6. Kanpal errors: when a `kanpal` tool returns a validation error, diagnose the specific constraint, address it, then retry the original operation once. Do not repeat the same failing call unchanged, and do not treat a Kanpal failure as permission to skip pre-flight verification.

## Pre-flight verification

Run these checks in order. Every check reads state only; while verification has not passed, no branch, worktree, workspace, specification file, or tracked reference is renamed, moved, or modified. Any failure or mismatch stops the run with a report and zero changes.

1. Resolve `<skill-directory>` (this skill's directory) and `<main-checkout>` (the `--repo` value, or the parent of the git common directory). Confirm the vendored adapter exists; a missing adapter is a stop condition.

   ```bash
   test -f "<skill-directory>/lib/host-runtime" || echo "STOP: missing adapter"
   ```

2. Detect the host runtime and stop on failure or on an `unknown` runtime. Inspect the JSON envelope; a non-zero status or `runtime: "unknown"` is a stop condition.

   ```bash
   bash <skill-directory>/lib/host-runtime detect
   ```

3. Verify the new key in Kanpal. Call tool `kanpal_get_issue` with `{"key": "<new-key>"}`. When the issue is not found or the call fails, stop with a report naming `<new-key>`; nothing is renamed.

4. Confirm the local `<old-key>` artifacts exist. At least one of these MUST be true; when none is, Kanpal and the local artifacts disagree — stop with zero changes.

   ```bash
   bash <skill-directory>/lib/host-runtime worktree-lookup --issue <old-key> --repo <main-checkout>
   git -C "<main-checkout>" show-ref --verify --quiet "refs/heads/<old-key>" && echo "branch exists"
   test -d "<main-checkout>/docs/specs/<old-key>" && echo "spec folder exists"
   ```

   Record the `worktree_path` and `workspace_id` returned by `worktree-lookup` (absent fields are recorded as empty) for the later workflow steps. When the old key has no worktree, record that fact in the report.

5. Conflict checks: the destination artifacts MUST NOT exist. Any hit is a stop condition reported before any mutation.

   ```bash
   git -C "<main-checkout>" show-ref --verify --quiet "refs/heads/<new-key>" && echo "STOP: branch <new-key> exists"
   test -e "<worktree-path-for-new-key>" && echo "STOP: worktree path <new-key> exists"
   test -e "<main-checkout>/docs/specs/<new-key>" && echo "STOP: docs/specs/<new-key> exists"
   git -C "<main-checkout>" worktree list --porcelain
   ```

   `<worktree-path-for-new-key>` is the `<new-key>` directory beside the old worktree path (`<dirname(old-worktree-path)>/<new-key>`). Also confirm no host workspace is already labeled `<new-key>` on a managed runtime; an existing `<new-key>` workspace is a stop condition.

6. Locate the specification folder for `<old-key>` per `## Spec folder location`. Zero or multiple matches stop the run and ask the operator.

Only after checks 1–6 pass does the rename workflow begin, in the sections that follow this one.

## Spec folder location

Resolve the specification folder to rename, in this order:

1. `docs/specs/<old-key>/` when that directory exists.
2. Otherwise, the `--spec <folder>` value when supplied and when that folder is the specification of `<old-key>`.
3. Otherwise, scan `docs/specs/*/` for the folder belonging to `<old-key>`: match the `name` field of `spec.json` and the spec file content (`requirements.md`, `design.md`, `tasks.md`, `brief.md`, `research.md`) for the old key.

   ```bash
   for spec in "<main-checkout>/docs/specs/"*/; do
     grep -q "<old-key>" "$spec/spec.json" 2>/dev/null && echo "spec.json match: $spec"
     grep -rql "<old-key>" "$spec" 2>/dev/null && echo "content match: $spec"
   done
   ```

Stop conditions for this step:

- Zero matches: stop and ask the operator which folder to use. When the `ask_user_question` tool is available, use it; otherwise report the ambiguity and stop.
- Multiple matches: stop and ask the operator which folder to use, with the same `ask_user_question`-when-available rule; never pick one by directory order or file date.
- A folder that belongs to another issue key is NEVER renamed, even when it mentions `<old-key>` in passing. Only a folder that owns `<old-key>` is renamed.

Record the resolved folder path as evidence: it is the folder the specification propagation step renames to `docs/specs/<new-key>/`.
