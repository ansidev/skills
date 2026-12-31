# kp-issue start

## When to use

Use this skill when the user asks to fix, correct, or resolve an issue in the kanpal. This skill will be activated to start working on the solution for the relevant kanpal issue.

## Arguments

Invocation: `/kp-issue start <issue-key> [--no-spec]` (for example, `/kp-issue start ASK-12` or `/kp-issue start --no-spec ASK-12`)

- Accept exactly one issue key and the optional `--no-spec` flag, in either order. Reject additional or unknown arguments before taking action.
- Parse the issue key from its positional token. If it is present, use it directly. Do NOT ask the user for the issue key.
- Without `--no-spec`, select the existing spec-backed mode. With `--no-spec`, select direct implementation mode.
- Do not select an issue by guessing.
- If no issue key is supplied, ask the user for one. Do not guess.

## Rules

1. MUST use available tools from `kanpal` MCP.
2. MUST call tool `kanpal_get_issue` with parameter `{"key": "<issue-key>"}` to get issue ID from field `id`.
3. MUST call tool `kanpal_update_issue` with parameter `{"id":"<issue-id>"}`.
4. NEVER set a issue status to `done` in this skill. Closing a issue is reserved for skill `kp-issue finish`, which the user runs explicitly after manual review.
5. When the implementation work finishes, stage exactly the issue-relevant files with `git add <files>`; then create local commit. NEVER push, and NEVER stage unrelated files, temp artifacts, or scratch output.
6. Before any host lifecycle operation, invoke `bash <skill-directory>/lib/host-runtime <operation> ...` and inspect its normalized JSON envelope. The adapter is vendored inside this skill at `lib/` so the installed skill directory is self-contained; if it is missing, stop and report the missing adapter instead of improvising with `herdr`/`hc` commands directly. If the adapter reports `runtime: "unknown"`, stop and report the detection error; never fall back to another host's command path. `herdr-tui` uses `herdr`; `herdr-desktop` uses `herdr-app` for window-side commands and `hc` for terminal/agent operations; `outside` performs no host commands.
7. Parse workspace/pane/terminal IDs only from the runtime adapter's structured result; never derive them from examples or sidebar ordering. Use non-focusing/background operations where the selected adapter supports them.
8. Worktree enforcement (HARD RULE): ALL implementation MUST happen inside the existing git worktree on branch `<issue-key>`, created during planning off the default branch. This skill MUST NOT create a worktree. If it does not exist, stop immediately and report the unexpected missing worktree to the user. NEVER read, edit, stage, or run any implementation step in the main repository checkout or on `main`/`master`. This applies even when `HERDR_ENV` is unset or the user says "just do it here".
9. Before the first implementation step, and again after any `cd` or checkout, verify Rule 7 with the Worktree gate below. The gate is a stop condition, not a suggestion.
10. Naming (HARD RULE): the worktree folder name, git branch name, and herdr workspace label MUST all be exactly the issue key `<issue-key>` (e.g. `KP-3`). NEVER use the bare project prefix (e.g. `KP`) as the worktree, branch, or label name; the project prefix drops the issue number and collides across issues of the same project.
11. Completion enforcement (HARD RULE): This skill MUST NOT return until every approved task in the specification is implemented, validation is run, a local commit is created, and the issue status is changed to `in-review`, in that order. Stopping after skill selection, after posting the spec pointer comment, after a subset of the approved tasks, before validation, before the commit, or before the status change is a violation. The skill drives the FULL workflow: assign → worktree gate → skill selection → spec approval verification → implementation of the approved tasks → validation → commit → status update.
12. Kanpal error handling: When kanpal tools return validation errors (e.g., "assign the issue to someone before this transition"), diagnose the specific constraint, address it (e.g., assign before status transition), then retry the original operation. Do not repeatedly retry the same failing operation without addressing the root cause.

## Worktree gate (MUST pass before any implementation)

Run both checks; every later step of this skill runs only after both succeed:

1. You are inside a linked worktree, not the main checkout:

   ```bash
   test "$(git rev-parse --git-dir)" != "$(git rev-parse --git-common-dir)"
   ```

2. You are on the issue branch `<issue-key>` (e.g. `KP-3`), not the default branch and not the bare issue key:

   ```bash
   test "$(git branch --show-current)" = "<issue-key>"
   ```

If either check fails, locate the existing issue worktree with `bash <skill-directory>/lib/host-runtime worktree-lookup --issue <issue-key>`. Inspect the JSON envelope. If no exact issue worktree exists, immediately stop and report the unexpected missing worktree; do not create one or continue with issue updates or implementation. On a lookup error, stop and report the error. If found, verify its directory and branch names are exactly `<issue-key>`; report any mismatch and stop without renaming or deleting anything. Change into the returned `data.worktree_path` and rerun both checks before implementation.

## Skill selection policy

Workflow: task → classify → resolve skills → execute → verify → report. Agent-agnostic: use whatever skill discovery and loading mechanism your agent provides.

- Always-on: project rules (e.g. `AGENTS.md`), coding conventions, and safety rules.
- Task-specific: skills matching the affected area (frontend, backend, database, docs, ...).
- Validation: skills for the checks the task needs (tests, linting, browser verification, ...).

Before implementing:

1. Understand the task, affected components, framework, and acceptance criteria.
2. Discover available skills from the global and project skill directories your agent is configured with.
3. Read each candidate skill's name and description to judge relevance.
4. Load the complete instructions of EVERY applicable skill before doing the work; load more later when new requirements or details make them relevant.
5. Follow all mandatory skills. If several apply, combine them; resolve conflicts using project rules, then explicit user requirements.
6. Prefer the smallest sufficient set. Do not load unrelated skills, and never claim a skill was applied unless you read and followed its instructions.
7. If the task is ambiguous, inspect the codebase first; ask for clarification only when necessary.
8. Before finishing, run the validation procedures required by the selected skills.

**MANDATORY**: You MUST complete the skill selection policy BEFORE the Specification handoff in step 8. Do not skip this step or assume no other skills apply.

## Instructions

1. Input is exactly one issue key and optional `--no-spec` flag, in either order. If the issue key is missing, ask for it; reject unknown or extra arguments.
2. Use tool `kanpal_get_issue` to retrieve the issue details with the resolved issue key. If the issue is not found, return a message indicating that the issue does not exist.
3. Before assigning or changing issue status, locate the existing issue worktree with `bash <skill-directory>/lib/host-runtime worktree-lookup --issue <issue-key>` and inspect its JSON envelope. If missing or invalid, stop immediately and report the unexpected error. Verify that its directory and branch names are exactly `<issue-key>` and that Git identifies it as a linked worktree. Retain its path and any workspace ID; remain in the current directory for managed-host launch if applicable.
4. Self-assign if unassigned (MUST come before status transition): if the issue (from `kanpal_get_issue`) has no assignee, assign it to yourself with `kanpal_assign_issue` (`{"id":"<issue-id>","user_id":"<your-user-id>"}`). Resolve `<your-user-id>` by calling `kanpal_get_me` (no parameters), which returns the connected agent's record; use its `id` field (an agent's id is also its user id). NEVER ask the user who the assignee is. If the issue is already assigned (to anyone, including you), leave the assignee unchanged. If `kanpal_get_me` fails or the assignment is refused (archived agent, outside the project's team), report it to the user and continue without reassigning anyone else.
5. If the issue status is `todo`, use tool `kanpal_update_issue` to change the status to `in-progress` and team to `agent`. The kanpal system requires the issue to be assigned (step 4) before this transition can succeed. Otherwise, if the issue status is `in-progress`, continue to the next step. If the issue status is done, return a message indicating that the issue has already been resolved.
6. If the Worktree gate does NOT pass yet (i.e., you are NOT already the agent running inside the issue's worktree) AND the host-runtime adapter reports a managed host that supports agent launch (`herdr-tui` or `herdr-desktop`, not `outside` or `unknown`), run the Herdr automation workflow below. The runtime is determined by running `bash <skill-directory>/lib/host-runtime detect`; do NOT gate this on the `HERDR_ENV` environment variable — desktop hosts expose the adapter even when `HERDR_ENV` is unset. If the gate already passes, you ARE the spawned agent: skip the automation and continue with step 7. If the runtime is `outside`, do not launch a separate agent; proceed inline via the Worktree gate. If it is `unknown`, stop and report the detection error.
7. Run the Worktree gate for issue branch `<issue-key>` (see above). This step MUST pass before any implementation step. All remaining steps run inside the worktree directory.
8. Select the implementation handoff from the parsed mode:

   - **Default spec-backed mode**: the specification for this issue was produced and approved during `kp-issue plan`. Locate the approved specification under `.kiro/specs/<feature>/`: the directory whose `spec.json` was created for this issue during planning and whose `approvals.tasks.approved` is `true`. If exactly one directory is unambiguously this issue's specification, use it. If none matches, or more than one could, stop and ask the user which directory to use; never guess.

     Read `requirements.md`, `design.md`, and `tasks.md`, then verify `spec.json` reports all three of:
     - `approvals.requirements.approved` is `true`
     - `approvals.design.approved` is `true`
     - `approvals.tasks.approved` is `true`

     If the directory is missing, stop and report the missing path. If any flag is not `true`, stop and report which phase is unapproved. A missing, ambiguous, or unapproved specification is an explicit stop, never a silent skip. Do not invoke `/kiro-impl` until all three approval flags are `true`.

     Once those gates pass, load `kiro-impl` against that specification directory and invoke `/kiro-impl` to execute the approved tasks in order. This skill does not re-plan or hand-implement them outside `kiro-impl`. If `kiro-impl` cannot be loaded, stop and report it.

   - **Direct mode (`--no-spec`)**: this mode is for directly implementable issues without requiring a Kiro specification. Skip only the Kiro specification and its approval metadata; do not look up or require `.kiro/specs/<feature>/`. The issue, assignment, worktree, and runtime preconditions above still apply. Require an available `/goal` command before implementation; if it is unavailable, stop and report that a compatible `/goal` provider is required. For Pi and oh-my-pi, `/goal` is provided by `tmonk/pi-goal-x`. Other coding agents need a compatible extension or plugin that provides `/goal`. The first implementation action is to invoke `/goal`; post the issue comment in step 9 first.

     Prepare `/goal` with the issue's implementation objective and these instructions:
     - Implement the solution using test-driven development (TDD): write a failing test, verify the failure, implement the smallest change, then verify it passes. Use the `test-driven-development` skill where available.
     - Use obra/superpowers `test-driven-development` and `verification-before-completion` where available. `/goal` does not automatically load these skills; keep the TDD and verification instructions explicit either way.
     - Verify the implementation and record measurable, reviewable evidence. Include the evidence location and observed value or result in the completion report.
     - Report any implementation or verification failure as a failure; do not describe the work as successfully verified unless the verification actually passed.

9. Before implementation, post one comment on the issue through the `kanpal` MCP tools. In default mode, name the specification directory and verified approval state. In direct mode, name `--no-spec` and the `/goal` handoff; no Kiro approval is required.

10. Run the selected handoff. For `kiro-impl`, follow the approved `tasks.md` order and dependencies; after each finished task, append a comment naming that task and its outcome. For `/goal`, invoke it first with the issue objective and the instructions in step 8, then use its completion report to capture the implementation outcome, verification command(s), verification result, and measurable evidence location and value. If the implementation or verification fails, report the discrepancy before deviating from the approved scope; do not silently redesign.

11. In either mode, run the validation procedures required by the selected skills, confirm `git rev-parse --show-toplevel` points inside the issue worktree, commit exactly the issue-relevant changes without pushing, and then change the issue status to `in-review`. Report the commit, validation results, and (for direct mode) measurable evidence. Never describe failed or unrun verification as passing.

## Managed host automation workflow (only when NOT already inside the issue worktree and a managed host is available)

Use this workflow to bootstrap the implementation environment automatically, using the existing worktree and workspace to start the Pi agent.

1. Look up the existing worktree and its workspace:

   ```bash
   bash <skill-directory>/lib/host-runtime worktree-lookup --issue <issue-key>
   ```

   Read `data.worktree_path` and, for Herdr TUI, `data.workspace_id` from the JSON result. If the worktree is missing, report the unexpected error and stop immediately; never create it. On lookup failure or a missing TUI workspace ID, report the error and stop — do not start the agent or implement the issue yourself.
2. Start the Pi agent with approval mode (act) and the issue prompt. For Herdr TUI, substitute `<workspace-id>` with the workspace ID returned in step 1.

   - Default spec-backed mode:

     ```bash
     bash <skill-directory>/lib/host-runtime agent-start --issue <issue-key> --workspace <workspace-id> --args "-a '/approval-mode act' '/skill:kp-issue start <issue-key>'"
     ```

   - Direct mode (`--no-spec`):

     ```bash
     bash <skill-directory>/lib/host-runtime agent-start --issue <issue-key> --workspace <workspace-id> --args "-a '/approval-mode act' '/skill:kp-issue start <issue-key> --no-spec'"
     ```

   For Herdr Desktop, run from the returned `data.worktree_path`; `--args` includes the executable and no workspace argument is needed.

   - Default spec-backed mode:

     ```bash
     cd "<worktree-path>" && bash "<skill-directory>/lib/host-runtime" agent-start --issue <issue-key> --args "pi -a '/approval-mode act' '/skill:kp-issue start <issue-key>'"
     ```

   - Direct mode (`--no-spec`):

     ```bash
     cd "<worktree-path>" && bash "<skill-directory>/lib/host-runtime" agent-start --issue <issue-key> --args "pi -a '/approval-mode act' '/skill:kp-issue start <issue-key> --no-spec'"
     ```

   Read the pane ID and agent name (TUI) or terminal ID (Desktop) from the launch result. On failure, report the error and leave the workspace for manual inspection.
3. Report the returned workspace and launch identifiers back to the user, then return control to them. Do not focus the workspace; the user will interact with the agent as needed and run skill `kp-issue finish <issue-key>` after reviewing the result.
