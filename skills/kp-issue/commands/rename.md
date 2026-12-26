# kp-issue rename

## When to use

Use this skill only when the user explicitly asks to rename an existing kanpal issue key, for example from `ASK-12` to `ASK-30`. The skill renames the artifacts that already exist for the old key — branch, worktree, host workspace, specification folder, and tracked references — and never creates a second branch, worktree, or workspace. It is the single place where an issue key may be changed; normal issue work stays in `kp-issue start` and issue closeout stays in `kp-issue finish`.

## Arguments

Invocation: `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`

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

   `<worktree-path-for-new-key>` is the `<new-key>` directory beside the old worktree path (`<dirname(old-worktree-path)>/<new-key>`). An existing `<new-key>` host workspace is covered by these branch and worktree-path conflict checks, because the adapter resolves workspaces by checkout path: a workspace already linked to `<worktree-path-for-new-key>` implies the destination path exists and is caught by the worktree-path check. No separate workspace-label enumeration is attempted; the adapter exposes no operation to list workspaces by label.

6. Locate the specification folder for `<old-key>` per `## Spec folder location`. Zero or multiple matches stop the run and ask the operator.

Only after checks 1–6 pass does the rename workflow begin, in the sections that follow this one.


For every ambiguity confirmation in this workflow, use the agent's `ask_user_question` tool as one multiple-choice question. Put the recommended option first; its description MUST begin with `Recommended:` and explain why. Include an `Other` option for user-provided input. Never continue with a rename based on an unrecognized answer or without explicit selection of a valid folder.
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

- Zero matches: stop and ask the operator which folder to use with the agent's `ask_user_question` tool as one multiple-choice question. Put `Stop and inspect` first with a description beginning `Recommended:` and explaining why choosing the correct owning folder is required for a safe rename; include `Other` for a user-provided folder or clarification. Do not rename until a valid owning folder is explicitly selected; any other, cancelled, unanswered, or unrecognized answer stops the run. If the tool is unavailable, report the ambiguity and stop.
- Multiple matches: stop and ask the operator which folder to use with the agent's `ask_user_question` tool as one multiple-choice question. Put `Stop and inspect` first with a description beginning `Recommended:` and explaining why choosing the correct owning folder is required for a safe rename; include `Other` for a user-provided folder or clarification. Never pick one by directory order or file date; do not rename until a valid owning folder is explicitly selected. Any other, cancelled, unanswered, or unrecognized answer stops the run.
- A folder that belongs to another issue key is NEVER renamed, even when it mentions `<old-key>` in passing. Only a folder that owns `<old-key>` is renamed.

Record the resolved folder path as evidence: it is the folder the specification propagation step renames to `docs/specs/<new-key>/`.

## Host and git rename

Run this section only after pre-flight checks 1–6 have passed. Every command uses the absolute `<main-checkout>` and `<skill-directory>` resolved in pre-flight; never rely on the current directory, because the old worktree directory disappears the moment the move succeeds.

1. Rename branch, worktree, and host workspace through the adapter:

   ```bash
   bash <skill-directory>/lib/host-runtime worktree-rename --from <old-key> --to <new-key> --repo <main-checkout>
   ```

   Call it exactly once. The adapter renames branch `<old-key>` to `<new-key>`, moves the worktree to `<worktree-path-for-new-key>`, and — on `herdr-tui` — opens the moved worktree in a workspace labeled `<new-key>`, moves the old workspace's panes into it, and closes the leftover stub tab and the old workspace. NEVER perform the underlying branch, worktree, or workspace operations by hand, and NEVER retry the call after a failure.

2. Inspect the JSON envelope. `ok: true` means the rename succeeded; record the `data` fields `worktree_path`, `branch`, `previous_worktree_path`, `previous_branch`, `workspace_id`, `previous_workspace_id`, `parent_workspace_id`, `panes_moved`, `stub_tab_closed`, and `host_relink`.

   - `ok: false` is a stop condition. Report the envelope's `error.code`, the `stage=<name>:` token from `error.message` (for example `stage=git-branch`, `stage=git-move`, `stage=workspace-open`, `stage=pane-move`, `stage=stub-tab-close`, `stage=old-workspace-close`, `stage=pane-list`, or `stage=destination-exists`), and the partial-state warning: the adapter never rolls back, so the branch, worktree, and workspace may be left mid-sequence and the operator inspects the reported stage and finishes by hand. Do not continue to spec propagation and do not claim completion.
   - `host_relink: "unsupported"` (the `outside` runtime) is a statement of fact, not a failure: plain git renamed the branch and moved the worktree, and there is no managed host workspace to relink. Record it as the runtime result and continue.
   - On `herdr-desktop`, the adapter refuses the op before any mutation with `error.code: RUNTIME_UNSUPPORTED`. Report the refusal and its message, and stop with zero changes.

3. Read the renamed workspace back through the adapter:

   ```bash
   bash <skill-directory>/lib/host-runtime workspace-get --workspace-id <new-workspace-id>
   ```

   `data.state: "found"` returns `label` and `checkout_path`. When `label` is not `<new-key>`, repair it once and re-read:

   ```bash
   bash <skill-directory>/lib/host-runtime workspace-rename --workspace-id <new-workspace-id> --label <new-key>
   bash <skill-directory>/lib/host-runtime workspace-get --workspace-id <new-workspace-id>
   ```

   Record the second read as evidence. A `WORKSPACE_GET_FAILED` or `WORKSPACE_RENAME_FAILED` envelope is reported and blocks completion; never guess the label and never fall back to host commands. On `outside`, `workspace-get` returns `data.state: "unsupported"` — record host verification as N/A rather than retrying.

4. Absolute-path handling: after the worktree move, the pre-rename working directory no longer exists. Address everything by absolute path — `git -C "<new-worktree-path>" ...` and `<new-worktree-path>/...` for files — and NEVER rely on the pre-move working directory, a relative path, or a bare `git` or `python3` call issued from the old shell location. The operator's own shell may still need a manual `cd`; report the new path when it does.

## Spec propagation

Rename the specification folder located in `## Spec folder location` to `docs/specs/<new-key>/`:

1. Move the folder from `<main-checkout>`. Use `git mv` for a tracked folder and a plain `mv` when the folder is untracked.

   ```bash
   git -C "<main-checkout>" ls-files --error-unmatch "docs/specs/<old-key>/spec.json" >/dev/null 2>&1 \
     && git -C "<main-checkout>" mv "docs/specs/<old-key>" "docs/specs/<new-key>" \
     || mv "<main-checkout>/<resolved-spec-folder>" "<main-checkout>/docs/specs/<new-key>"
   ```

   An existing `docs/specs/<new-key>/` was already rejected in pre-flight; never overwrite it.
2. Set the `name` field of `docs/specs/<new-key>/spec.json` to `<new-key>`.
3. Update document titles that name the issue key and internal path references (`docs/specs/<old-key>`, the old branch, the old worktree path) across the spec documents.
4. Leave commit SHAs, dates, and historical narrative facts untouched: a statement about what was true at the time is not renamed.

A folder belonging to another issue key is never renamed (see `## Spec folder location`).

## Tracked reference sweep

Run every command from the new worktree path, using absolute paths:

```bash
git -C "<new-worktree-path>" grep -l "<old-key>"
```

For each listed file, update only the occurrences that name this issue — its key, branch, worktree path, or `docs/specs/<old-key>` path. Preserve occurrences of other `ASK-N` keys and historical claims (commit subjects, past-tense narrative, dates, SHAs) even when they mention `<old-key>`. Do not edit files outside this list, do not rewrite commit messages or git history, and do not renumber other stale keys repo-wide.

Then re-run the sweep and record the residue:

```bash
git -C "<new-worktree-path>" grep -n "<old-key>"
```

Zero matches is the expected result. Any remaining match is recorded in the report with its file, line, and the reason it was preserved (other issue key, historical claim, or deliberate quotation); a remaining match without a recorded reason is an unresolved check and blocks completion.

## Verification checklist

Every item needs fresh command or MCP evidence gathered during this invocation; nothing is carried over from an earlier run. A failed check is reported with its output, and completion is NEVER claimed while any check fails.

1. Tracked references: `git -C "<new-worktree-path>" grep "<old-key>"` returns no tracked occurrence — or every remaining occurrence is listed with its preservation reason.
2. Branch and worktree: `git -C "<main-checkout>" worktree list --porcelain` shows `worktree <new-worktree-path>` with `branch refs/heads/<new-key>`, and `git -C "<main-checkout>" show-ref --verify --quiet "refs/heads/<old-key>"` finds no old branch.
3. Host workspace: `bash <skill-directory>/lib/host-runtime workspace-get --workspace-id <new-workspace-id>` returns `state: "found"`, `label: "<new-key>"`, and `checkout_path: "<new-worktree-path>"`. On `outside`, record N/A (`state: "unsupported"`); on `herdr-desktop` the rename was refused before mutation, so record the refusal.
4. Spec folder: `test -d "<main-checkout>/docs/specs/<new-key>"` succeeds, `test -e "<main-checkout>/docs/specs/<old-key>"` fails, and `spec.json` `name` equals `<new-key>`.
5. Repository tests: when `<new-worktree-path>/tests/` exists, run the literal command

   ```bash
   (cd "<new-worktree-path>" && python3 -m unittest discover -s tests -p 'test_*.py')
   ```

   and record the pass/fail summary. When the worktree has no `tests/` directory, record the item as N/A with that reason.
6. Report: print the checklist using the template in `## Report`, one row per check, with the command output as evidence.

## Report

Print the results as this stable markdown table so reports are comparable across runs:

```
## Rename report — <old-key> -> <new-key>

| Check | Result | Evidence |
|---|---|---|
| Branch and worktree | renamed / FAILED | `worktree-rename` envelope: worktree_path `<new-path>`, branch `<new-key>`, host_relink `<done>` or `<unsupported>`; `git worktree list --porcelain` excerpt |
| Host workspace | label `<new-key>` / N/A (`outside`) / REFUSED (`herdr-desktop`) / FAILED | `workspace-get` envelope (workspace_id, label, checkout_path); `workspace-rename` envelope when a repair ran |
| Spec folder | `docs/specs/<new-key>` / FAILED | `git mv` or `mv` result; `spec.json` `name`; updated titles and path references |
| Tracked reference sweep | clean / preserved (n occurrences listed) / FAILED | `git grep <old-key>` output, or each remaining occurrence with its preservation reason |
| Repository tests | pass (`N` tests) / FAIL / N/A (no `tests/`) | `python3 -m unittest discover -s tests -p 'test_*.py'` summary |
```

Every row must carry fresh evidence from this run. Any FAILED row means the rename is not complete, and the report says so explicitly.
