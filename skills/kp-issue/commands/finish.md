# kp-issue finish

## When to use

Use this skill ONLY when the user explicitly asks to finish a kanpal issue, after the user has manually reviewed the staged changes and confirmed the implementation is OK. This skill is the single place where a kanpal issue may be moved to `done`.

## Arguments

Invocation: `/kp-issue finish [--issue | -i] <issue-key> [--base | -b] <base-branch> [--cancel] [--yes | -y]`

| Argument            | Required                          | Value                                                |
| ------------------- | --------------------------------- | ---------------------------------------------------- |
| `--issue` / `-i`    | always                            | `<issue-key>`, e.g. `KAN-10`                         |
| `--base` / `-b`     | only when `--cancel` is NOT given | `<base-branch>`, e.g. `develop` or `origin/develop`  |
| `--cancel`          | optional flag, takes no value     | when present, cancel the issue instead of merging it |
| `--yes` / `-y`      | optional flag, takes no value     | when present, enable auto-approval if all required inputs are provided |

Parsing rules:

- Detect `--yes` and `-y` by presence anywhere in the invocation, independently of argument order. Set `AUTO_YES=true` if either `--yes` or `-y` appears anywhere; set `AUTO_YES=false` if neither appears.
- Parse `<issue-key>` from the value token after either `--issue` or `-i` and `<base-branch>` from the value token after either `--base` or `-b`. Arguments may appear in any order; a flag is not a value.
- `--cancel` is detected by its presence only. Set `IS_CANCEL=true` when given, otherwise `false`.
- If `--issue` or `-i` is missing or has no value, ask the user for the issue key (do not guess).
- If `--cancel` is given, `--base` and `-b` are ignored and not required.
- If `--cancel` is not given and `--base` or `-b` is missing or has no value, ask the user for the base branch (do not guess).
- Resolve missing required inputs before starting either workflow, even when `AUTO_YES=true`.
- When `AUTO_YES=true` and all required inputs (`--issue`, and `--base` unless `--cancel`) are provided, state the plan and continue without calling `ask_user_question` for plan confirmation (Merge workflow step 1.1).
- When `AUTO_YES=false`, ask the user to confirm the plan once before continuing (Merge workflow step 1.1).
- Auto-approval only skips confirmation prompts. Missing information and unsafe states still require user input; `--yes` and `-y` never authorize the forced operations forbidden in Rule 6.

## Rules

Every interactive confirmation gate in this workflow — plan confirmation, knowledge review, closure confirmation, and any user decision required by an unsafe state — MUST use the agent's `ask_user_question` tool as one multiple-choice question. Independently shape each question at the gate: put its recommended option first with a description beginning `Recommended:` and explaining why; include `Other` for user-provided input. A recognized approval advances only the corresponding gate. Other, cancellation, no answer, or an unrecognized answer does not advance it. For an unsafe state, ask one such structured question that names the state and offers the safe recommended action first; do not force the operation unless Rule 6 explicitly permits it. Missing required inputs are clarification requests, not confirmation gates: ask for the missing value and do not proceed until supplied. `AUTO_YES=true` keeps the documented no-prompt path and recorded pre-approval behavior when the required inputs are present; do not call `ask_user_question` for those auto-approved confirmations.

1. MUST use available tools from `kanpal` MCP.
2. Respond to the user in English only, regardless of the language the user writes in.
3. Follow the Cancel workflow when `--cancel` is given; otherwise follow the Merge workflow.
4. Use the shared `<skill-directory>/lib/host-runtime` adapter for host lifecycle operations. It detects `herdr-tui`, `herdr-desktop`, or `outside`; an `unknown` result is a stop condition and must never cause a fallback command path. `outside` is an explicit N/A host-cleanup result; git worktree and branch cleanup remains mandatory.
5. NEVER set the issue status to `done` (Merge workflow) or `cancelled` (Cancel workflow) outside this skill, and never set `done` until every prior step of this skill has succeeded.
6. NEVER force-push, force-merge, force-remove a worktree (`git worktree remove --force`), force-delete a branch (`git branch -D`), or auto-abort a rebase unless user confirms or it is defined explicitly in the skill instructions. The only such exception is the Cancel workflow, which MUST clean up with forced removal (it force-removes the worktree and branch by design through the host adapter).
7. MUST call tool `kanpal_get_issue` with parameter `{"key": "<issue-key>"}`.
8. MUST call tool `kanpal_update_issue` with parameter `{"id":"<issue-id>"}`.
9. A completion report MUST list evidence or an explicit N/A result for every checklist item. It MUST NOT describe an incomplete checklist as completion.
10. Knowledge MUST describe the issue's actual implementation (Rules: see Knowledge recording). NEVER derive the knowledge document from the closeout workflow itself (merge, rebase, commit, cleanup steps).
11. NEVER set the issue status to `done` until the knowledge has been approved through the Knowledge review gate and closure has been confirmed separately. With `AUTO_YES=true`, record `Approved before closing issue` (decision, issue key, and timestamp) before setting status to `done`; this is the recorded pre-approval that replaces the closure prompt. With `AUTO_YES=false`, ask for the separate closure confirmation with `ask_user_question` after knowledge approval. Auto-approval only skips confirmation prompts after required inputs are present; it never bypasses missing-input or unsafe-state decisions and never authorizes any forced operation forbidden in Rule 6.
12. NEVER create any report file; all knowledge reports output to the terminal/window only. No file writing is performed as part of this skill.

## Closeout checklist

Every closeout run verifies these items in order: issue status, committed/merged state (or explicit N/A for a terminal verification), Git worktree absence, issue branch absence, knowledge result (document path plus recorded review approval and lessons-learned outcome), and runtime/host workspace absence. Runtime cleanup is the **final checklist item**. Each item needs fresh command or MCP evidence, not an assumption from a prior run. Any missing or failed evidence is reported as incomplete; do not make an unqualified completion report.

## Issue scope detection

Run this before generating any knowledge document (Merge workflow step 5):

1. Read the issue title and description returned by `kanpal_get_issue` for this `<issue-key>`.
2. Extract the keywords that describe the implementation domain: technical terms, feature names, affected component or skill names, and artifact names (for example `skill`, `tests`, `config`, `docs`, `script`, `bug`, `refactor`, `review gate`).
3. Map the extracted keywords to a knowledge template with the lookup table below. Multi-word phrases and their synonyms match the same template; a single keyword match is enough to select its template.

| Keywords | Knowledge template |
|---|---|
| `skill`, `SKILL.md`, `instruction`, `workflow`, `frontmatter`, `argument` | skill-authoring |
| `test`, `tests`, `unittest`, `assertion`, `contract`, `regression` | testing |
| `config`, `config.yaml`, `settings`, `flag`, `default`, `install` | configuration |
| `docs`, `documentation`, `dependency`, `README`, `reference` | documentation |
| `script`, `shell`, `adapter`, `host-runtime`, `worktree`, `workspace` | scripting-runtime |
| `fix`, `bug`, `error`, `failure`, `crash`, `regression` | bugfix |
| `refactor`, `rename`, `cleanup`, `restructure` | refactoring |
| (no match) | generic |

4. A repository settings file `<main-checkout>/.kp-issue-finish.json` may carry a `template_mappings` object that extends or overrides this table (`{"<keyword>": "<template>"}`); apply the user mappings before the built-in table so the user can customize keyword-to-template selection without editing this skill.
5. When no keyword matches, fall back to the `generic` template and flag the document for explicit user review (state that no template matched the issue scope).
6. Display the detected scope (matched keywords) and the selected template to the user before generating the knowledge document. The user may override the selected template; use the override for this run.

## Knowledge recording

Run these steps in Merge workflow step 5 before writing any knowledge document:

1. Gather implementation evidence from the issue's own branch, never from this closeout run:
   - `git -C <worktree-path> log --oneline <base-branch>..<issue-key>` for the commit subjects and messages.
   - `git -C <worktree-path> diff --stat <base-branch>...<issue-key>` for the changed files and their size.
   - Read the changed files (and their diffs where needed) to extract the concrete technical details the issue implemented: behavior, arguments, flags, data formats, files, and tests.
2. Write the knowledge document from that evidence in the template selected by Issue scope detection. It MUST describe the issue's actual implementation and never describe the merge, rebase, commit, or cleanup workflow steps unless those steps are the issue's implemented subject. Do not write generic skill workflow text as the implementation summary.
3. The knowledge document follows the `add-knowledge` rules (preferred update of an existing document, KB project slug from the coding repository basename, content-dir-relative path `projects/<repo-slug>/<issue-key-lowercase>-<slug>`).
4. Present the drafted knowledge to the user through the Knowledge review gate and record the approval outcome before writing the final document. **`AUTO_YES=true`**: show the complete draft, detected scope keywords, and selected template for visibility without calling `ask_user_question`; record `Approve knowledge` as pre-approved (approver: user, timestamp, selected template, and scope keywords), then write the knowledge document without asking. **`AUTO_YES=false`**: use the interactive Knowledge review gate below.

## Knowledge review gate

Knowledge is never written on unreviewed knowledge. After the draft knowledge exists (Merge workflow step 5):

1. **`AUTO_YES=true`**: show the user the complete draft document (selected template, detected scope keywords, and full draft body) for visibility only, without calling `ask_user_question`. Record `Approve knowledge` as pre-approved (approver: user, timestamp, selected template, and scope keywords), then write the knowledge document without asking.
2. **`AUTO_YES=false`**: show the user the complete draft document (selected template, detected scope, and the full draft body) and ask with `ask_user_question` (the agent's tool) as one multiple-choice question for exactly one of: `Approve knowledge`, `Revise knowledge`, `Reject knowledge`, or `Other` for user-provided input. Put the recommended `Approve knowledge` option first, with a description beginning `Recommended:` and explaining that approval allows the reviewed knowledge to be recorded. Only an explicit recognized `Approve knowledge` selection approves this gate; `Other`, cancellation, no answer, or an unrecognized answer does not.
3. `Revise knowledge`: ask for the revisions, apply them, and show the draft again for another decision until the user chooses `Approve knowledge` or `Reject knowledge`.
4. `Reject knowledge`: stop the closure. Do not write the document, do not change the issue status, and report that the issue stays unchanged (Cancel Closure of the process).
5. `Approve knowledge`: record the approval (approver, timestamp, selected template, scope keywords) and write the knowledge document. Then ask a separate closure confirmation with the agent's `ask_user_question` tool as one multiple-choice question before Merge workflow step 8: closing the issue is a separate closure confirmation, not part of the knowledge approval. Put **Confirm closure** first, with a description beginning `Recommended:` and explaining why; include **Keep issue open** and `Other` for user-provided input. Only a recognized **Confirm closure** selection advances; any other, cancelled, unanswered, or unrecognized answer stops without changing status.
6. Log both approvals with the issue key, decision, and timestamp in the run report so the audit trail exists; the issue stays unchanged if either step is missing.

## Lessons learned

After the knowledge document is written and before setting the issue status to `done` (Merge workflow step 5.5 and 8):

1. Extract the key lessons from the issue's own evidence: the issue description, the issue comments, the commit log, and the implementation diff — what worked, what did not, and recommendations for future issues.
2. Structure each entry with a title, description, tags (including `lessons-learned` and the issue key), issue reference, and date. Keep the entries append-only: add a new entry instead of overwriting or rewriting existing lessons.
3. Save the entries to project memory with `memory_add` using `target: "project"`, category `insight` (or `failure` for what did not work), and the `lessons-learned` tag. Link the entry to the knowledge document path recorded in this run.
4. Confirm the entries are retrievable with `memory_search` (query the issue key or a topic keyword) so future issues with similar keywords can reference them.
5. If project memory is unavailable or the call fails, warn, continue without blocking the closure, and record the warning as the lessons-learned evidence in the report.

## Terminal-status verification

When `kanpal_get_issue` returns `done` or `cancelled`, do not return early and do not repeat a merge, rebase, status transition, or forced cancel cleanup. Instead, run the Closeout checklist as verification-only:

1. Record the terminal issue status as verified.
2. Resolve `<main-checkout>` and use `git -C <main-checkout> worktree list --porcelain` plus `git -C <main-checkout> branch --list <issue-key>` to verify whether the issue worktree and branch are absent. A present resource is incomplete, not an implicit success.
3. Record commit/merge and knowledge as N/A unless their prior evidence is available in the issue activity; never fabricate it.
4. Invoke `bash <skill-directory>/lib/host-runtime detect` and inspect its JSON envelope. If it is `unknown`, report the detection error as incomplete and stop. If it is `outside`, record runtime cleanup as N/A. Otherwise run `workspace-lookup --issue <issue-key> --worktree-path <expected-worktree-path>`: a `found` result is followed by `workspace-close --issue <issue-key> --workspace-id <workspace-id>` (or `--terminal <address>` on Desktop) and a final `workspace-lookup` whose `not_found` state verifies absence; a `not_found` lookup result verifies absence directly and close is never invoked. The adapter must never be replaced with direct `herdr` or `hc` commands.
5. Report every checklist item and its evidence. If any required verification is incomplete, state that plainly rather than reporting completion.

## Cancel workflow (`--cancel` given)

Do NOT commit, rebase, or merge the issue worktree branch, and do NOT add knowledge.

1. Call tool `kanpal_get_issue` with `{"key": "<issue-key>"}`. If the issue is not found, stop and say so. Read `id` from the result (<issue-id>).
2. Update the issue status: call `kanpal_update_issue` with `{"id": "<issue-id>", "status": "cancelled"}`. If the call fails, stop and report the failure; do not clean up.
3. Clean up the host agent (if any): run `bash <skill-directory>/lib/host-runtime workspace-lookup --issue <issue-key> --worktree-path <worktree-path>` first (resolve `<worktree-path>` with `worktree-lookup`; on Desktop the lookup matches live terminals by issue label or working directory). Only when the lookup result is `found`, invoke `workspace-close --issue <issue-key> --workspace-id <workspace-id>` (or `--terminal <address>` per found terminal); a `not_found` or `unsupported` lookup result means there is nothing to close and close must not be called. A lookup failure (`ok: false`) is reported as cleanup incomplete. Best-effort; report any `RUNTIME_UNSUPPORTED`/`NO_HOST_AGENT` error but do not stop. Then clean up the git worktree and branch (Cancel workflow only, forced by design): `(cd <main-checkout> && bash <skill-directory>/lib/host-runtime worktree-remove --issue <issue-key> --force)`. The adapter uses `wt remove` when worktrunk is installed, plain `git worktree remove` + `git branch -D` otherwise. Run from the main checkout, never inside the worktree being removed. Only touch paths named `<issue-key>`.
4. Report to the user what you have done as a checklist.

## Merge workflow (`--cancel` not given)

Use `<issue-key>` and `<base-branch>` from the arguments. Ask only for values that are missing. Never push.

The skill may be started from ANY directory (main checkout, the worktree, or elsewhere). Never rely on the current directory: resolve `<main-checkout>` and `<worktree-path>` in step 1, then run every git command with `git -C <worktree-path> ...` (issue branch work) or `git -C <main-checkout> ...` (base branch work and cleanup). Do not `cd`.

1. Pre-flight:
   1. State the plan: rebase and fast-forward merge `<issue-key>` onto `<base-branch>`, then clean up its worktree, branch and Herdr workspace. NEVER rebase or merge onto a guessed base. **`AUTO_YES=true`**: State the plan and continue without calling `ask_user_question` for plan confirmation. **`AUTO_YES=false`**: Ask with the agent's `ask_user_question` tool as one multiple-choice question. Put **Confirm plan** first with a description beginning `Recommended:` and explaining the verified base and planned closeout; include **Revise plan**, **Cancel**, and `Other` for user-provided input. Only a recognized **Confirm plan** selection proceeds; all other, cancelled, unanswered, or unrecognized answers stop before continuing.
   2. Resolve `<main-checkout>`: `git rev-parse --path-format=absolute --git-common-dir`, strip the trailing `/.git`. If the current directory is not inside a git repo, ask the user for the repo path.
   3. Call `kanpal_get_issue` with `{"key": "<issue-key>"}`. If not found, stop and say so. Read `id` (<issue-id>). If the status is already `done` or `cancelled`, run **Terminal-status verification** and stop; do not return an unqualified completion report.
   4. Resolve `<worktree-path>`: `git -C <main-checkout> worktree list --porcelain`, the `worktree <path>` block whose `branch refs/heads/<issue-key>` matches. If none is found, stop and report (if the branch exists without a worktree, ask the user).
   5. Invoke `bash <skill-directory>/lib/host-runtime detect` and inspect its normalized JSON envelope before any host lifecycle operation. If it is `unknown`, stop and report. If it is a managed runtime, resolve the host workspace ID of `<issue-key>` now with `bash <skill-directory>/lib/host-runtime worktree-lookup --issue <issue-key>` and remember it as `<workspace-id>` (empty if none). Also remember `<worktree-path>` from the envelope's `worktree_path`. The `lib/host-runtime` adapter is vendored inside this skill at `lib/`; if it is missing from the installed skill directory, do NOT improvise with `herdr`/`hc` commands directly — report the missing adapter and continue with the git-only steps.
2. Commit:
   1. Run `git -C <worktree-path> status --porcelain`. If there are unstaged or untracked changes, ask the user how to handle them before continuing. Never use `git add -A` or `git commit -a`.
   2. If there are staged changes, commit only them (`git -C <worktree-path> commit`) with a Conventional Commit message whose scope is the issue key:

      ```
      <type>(<issue-key>): <description>
      ```

      For example: `feat(AK-2): update kp-issue start`. Infer `<type>` (feat, fix, refactor, docs, test, chore, ...) and write a concise description summarizing the issue title.
   3. If nothing is staged, verify `git -C <worktree-path> log <base-branch>..<issue-key>` has commits. If it has none, the work was never committed: stop and report. If it has commits, continue (rerun case).
3. Rebase:
   1. If `<base-branch>` is a remote ref (e.g. `origin/develop`), run `git -C <worktree-path> fetch <remote>` for that remote only. If the fetch fails, stop and report.
   2. Invoke the `wt-rebase` skill through the active agent's supported skill mechanism, preserving `<base-branch>` and `<worktree-path>` as the exact values resolved above:
   - Codex: `$wt-rebase --base <base-branch> --worktree-path <worktree-path>`
   - OpenCode: `@wt-rebase --base <base-branch> --worktree-path <worktree-path>`
   - Common: `/wt-rebase --base <base-branch> --worktree-path <worktree-path>`
   - Pi/omp: `/skill:wt-rebase --base <base-branch> --worktree-path <worktree-path>`

   This invokes the `wt-rebase` skill; do not execute `wt-rebase` as a shell command. NEVER run `git rebase` outside the loaded `wt-rebase` procedure.

   If the session has no separate skill-call tool, check whether the `wt-rebase` instructions are already loaded and can be followed with the available tools. When they can, follow the already loaded `wt-rebase` instructions with the exact `<base-branch>` and `<worktree-path>` above, preserving every safety check and stop condition. The missing separate tool alone is not evidence that rebase is unavailable. Do not improvise a replacement procedure.

   If no supported path can execute the loaded procedure, name the specific unavailable capability and distinguish it from an invocation path that was not tried. Continue independent, safe steps permitted by this workflow, and identify any steps that remain incomplete.
   3. If `wt-rebase` cannot complete (unresolvable conflict, failed check, or it asks the user), stop, show `git -C <worktree-path> status`, and report. Do not abort the rebase yourself. The issue status stays unchanged.
4. Merge from the main checkout:
   1. All commands in this step use `git -C <main-checkout>`. Let `<local-base>` be `<base-branch>` without the remote prefix (`origin/develop` -> `develop`).
   2. Inspect `git -C <main-checkout> status --porcelain` before checkout, fast-forward, merge, or cleanup. Classify every untracked path against the paths the next Git operation could write (the base branch update and `<issue-key>` diff). Continue when files are unrelated untracked paths and leave them untouched. Stop before mutation only when an untracked path would overwrite or conflict with a written path; name that path and explain the operation. Staged or modified tracked files remain a stop-and-ask condition.
   3. `git -C <main-checkout> checkout <local-base>`. If `<local-base>` is behind its remote counterpart, fast-forward it (`git -C <main-checkout> merge --ff-only <remote>/<local-base>`); if it cannot be fast-forwarded, stop and ask the user.
   4. `git -C <main-checkout> merge --ff-only <issue-key>`. If it fails, stop and report (do not create a merge commit).
   5. Verify: `git -C <main-checkout> merge-base --is-ancestor <issue-key> <local-base>` must succeed. If the merge was already done in a previous run, this check passes and you continue.
5. Add knowledge: follow **Issue scope detection**, **Knowledge recording**, **Knowledge review gate**, and **Lessons learned**.
   1. Detect the issue scope and select the knowledge template; show both to the user and accept an override.
   2. Gather the implementation evidence from the branch and draft the knowledge document, then branch by `AUTO_YES`. **`AUTO_YES=true`**: show the complete draft and detected scope to the user for visibility, record `Approve knowledge` as pre-approved (approver: user, timestamp, selected template, and scope keywords), then write the knowledge document without asking. **`AUTO_YES=false`**: run the interactive knowledge review gate (`ask_user_question` -> `Approve knowledge` / `Revise knowledge` / `Reject knowledge`), including the revise loop. On `Reject knowledge`, stop without writing knowledge and without changing the issue status. After interactive approval, ask the separate closure confirmation before proceeding.
   3. On approval, use skill `add-knowledge` to write the draft into the OpenKnowledge base (via the `kb-okf` MCP), following its path and lint rules. Resolve the KB project slug from the current coding repository's basename, not from the issue-key prefix or tracker project. Issue notes live at the content-dir-relative path `projects/<repo-slug>/<issue-key-lowercase>-<slug>` (on disk `knowledge/projects/<repo-slug>/...`). NEVER write the path under `projects/kanpal/` unless the repository is actually kanpal, and never write it as `knowledge/projects/...` or `knowledge/knowledge/...`. If this step fails, warn, continue, and mention it in the report. Evidence to record: the knowledge document path (or update result) returned by the tool, the recorded review approval, or the explicit warning/N/A.
   4. Save the lessons learned to project memory and record the `memory_add`/`memory_search` outcome (or the warning fallback).
   5. Report output: all knowledge reports output to the terminal/window only. No `CLOSEOUT_REPORT.md` file is written. Report this outcome as N/A (file writing not supported).
6. Runtime cleanup and final verification item: run `bash <skill-directory>/lib/host-runtime workspace-lookup --issue <issue-key> --worktree-path <worktree-path>` for every managed runtime, regardless of who created the workspace. Only when the lookup result is `found`, run `workspace-close --issue <issue-key> --workspace-id <workspace-id>` (or `--terminal <address>` for each found terminal); it only closes the workspace in the runtime environment and does not touch git. When the lookup result is `not_found`, record "workspace not found" and do not call close. A lookup or close failure is incomplete: report it and do not claim completion. After cleanup, run `workspace-lookup` again as final verification: `not_found` confirms absence, `found` after a close attempt is incomplete. For `outside`, record runtime cleanup as N/A. Never touch workspaces belonging to other issues. Evidence to record: the cleanup lookup envelope, the close envelope when a close was attempted, and the final verification lookup envelope, or the `outside`/`unknown` classification.
7. Git cleanup (only after merge is verified and runtime close is done; never gated on the Herdr check; use `git -C <main-checkout>` so the removal never targets a directory you are inside):
   1. Use `<worktree-path>` from step 1.2 (re-run `git -C <main-checkout> worktree list --porcelain` if unsure; if it is no longer listed, it was already removed).
   2. If it still exists, run `git -C <worktree-path> status --porcelain`. If not empty, stop and ask the user before deleting anything.
   3. Remove it with `bash <skill-directory>/lib/host-runtime worktree-remove --issue <issue-key>` (no `--force`; the adapter uses `wt remove` when worktrunk is installed, plain `git worktree remove` + `git branch -D` otherwise). If the adapter reports `WORKTREE_NOT_FOUND`, report it as already removed and continue.
   4. Delete the branch with `git -C <main-checkout> branch -d <issue-key>` (never `-D`). If git refuses because it is not fully merged, stop and ask the user. If the branch does not exist, report it as already deleted and continue.
   5. Verify absence: `git -C <main-checkout> worktree list --porcelain` must contain no `worktree <path>` block for `refs/heads/<issue-key>`, and `git -C <main-checkout> branch --list <issue-key>` must return empty. Evidence to record for each: the verification command output.
   6. Only touch the worktree and branch named `<issue-key>`.
8. Close the issue only after the preceding checklist has evidence for every applicable item. **`AUTO_YES=true`**: before changing status, record `Approved before closing issue` with the issue key and timestamp; do not call `ask_user_question` for closure. **`AUTO_YES=false`**: require the separate closure confirmation through `ask_user_question` after knowledge approval. Then call `kanpal_update_issue` with `{"id": "<issue-id>", "status": "done"}` only when the applicable approval evidence is recorded. If approval evidence is missing, any required input is missing, or an unsafe state requires a decision, stop without changing status and ask/report as appropriate.
9. Report every closeout checklist item (commit, rebase, merge, knowledge, runtime cleanup, worktree/branch cleanup, status) with its evidence, N/A reason, or incomplete warning, using the output format below. Each item must reflect a freshly gathered command or MCP result.

### Report output format (stable template)

Every checklist row MUST have exactly one Verdict: `PASS`, `FAIL`, or `FAIL_THEN_PASS`. Use `PASS` only when the checklist item succeeds on its first attempt and evidence establishes success. Use `FAIL_THEN_PASS` only when the first attempt fails but reconciliation succeeds and establishes final completion. Use `FAIL` when the item does not reach successful final completion, including N/A, unresolved warning, unchanged, failed, incomplete, missing, or evidence that does not establish final success after reconciliation. When the verdict is `FAIL_THEN_PASS`, its Evidence cell shall state that the first attempt failed and reconciliation subsequently succeeded.

Use this markdown template for every run so reports are comparable across runs:

```
## Closeout report — <issue-key>

| # | Checklist item | Result | Verdict | Evidence |
|---|---|---|---|---|
| 1 | Issue status | done / cancelled / UNCHANGED | PASS / FAIL / FAIL_THEN_PASS | kanpal_get_issue result: status=`<status>` (issue id `<issue-id>`) |
| 2 | Commit / merge | merged / N/A | PASS / FAIL / FAIL_THEN_PASS | `<local-base>` now at `<sha>`; merge-base --is-ancestor <issue-key> <local-base>: success |
| 3 | Rebase | rebased / N/A | PASS / FAIL / FAIL_THEN_PASS | wt-rebase result / conflict state |
| 4 | Git worktree | absent / PRESENT (incomplete) | PASS / FAIL / FAIL_THEN_PASS | `git -C <main-checkout> worktree list --porcelain` excerpt |
| 5 | Issue branch | absent / PRESENT (incomplete) | PASS / FAIL / FAIL_THEN_PASS | `git -C <main-checkout> branch --list <issue-key>` output |
| 6 | Knowledge | recorded (path `<path>`, template `<template>`) / warned (reason `<reason>`) / N/A | PASS / FAIL / FAIL_THEN_PASS | add-knowledge result, detected scope keywords, template used, and recorded `Approve knowledge` decision (interactive or pre-approved under `AUTO_YES=true`) |
| 7 | Knowledge review gate | approved (interactive decision logged or pre-approved under `AUTO_YES=true`) / REJECTED (closure halted) / MISSING (incomplete) | PASS / FAIL / FAIL_THEN_PASS | `Approve knowledge` outcome and timestamp; `Approved before closing issue` with issue key and timestamp for auto mode, or `ask_user_question` decision plus separate closure confirmation for `AUTO_YES=false` |
| 8 | Lessons learned | saved (`memory_add` target project, tag `lessons-learned`) / warned (reason `<reason>`) / N/A | PASS / FAIL / FAIL_THEN_PASS | `memory_add` result and `memory_search` verification |
| 9 | Runtime / host workspace | closed (workspace closed) / not found (workspace not found) / N/A (`outside`) / INCOMPLETE (lookup/close failed) | PASS / FAIL / FAIL_THEN_PASS | cleanup lookup + close (when attempted) + final verification lookup envelopes |
| 10 | Issue status (final) | done / unchanged (reason `<reason>`) | PASS / FAIL / FAIL_THEN_PASS | kanpal_update_issue result (when applicable) |

For every checklist operation row, set `Verdict` to `PASS` only when the operation succeeds with no warning or other non-success condition. Set it to `FAIL` for every other outcome, including warning, failure, incomplete, and N/A. For example, a strict-success operation with `Result` of `Completed` and no warning has `Verdict` set to `PASS`; a successful operation with a warning has `Result` describing its success and `Verdict` set to `FAIL`; an operation with `Result` of `N/A` also has `Verdict` set to `FAIL`.

### Evidence notes
- <bullet per item, including the exact command or tool call and its key output>
- Any incomplete or N/A items must be stated explicitly with the reason; do not paraphrase as completion.
- Item 10 (Closeout report) is always N/A: no file writing is performed; all knowledge output goes to the terminal/window only. Do not create or reference `CLOSEOUT_REPORT.md`.
```
