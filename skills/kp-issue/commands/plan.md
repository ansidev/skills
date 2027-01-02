# kp-issue plan

Prepare an issue for implementation by generating and approving a specification when discovery determines one is needed. When discovery explicitly determines no specification is needed, complete a direct implementation handoff. For the spec-backed path, ask whether to proceed with `kp-issue start` after the issue is verified in `todo`.

## Arguments

Invocation: `/kp-issue plan <issue-key>` (for example, `/kp-issue plan KP-12`)

- The issue key is the first positional token in the invocation, i.e. the token immediately following `/kp-issue plan`, with no flag prefix (e.g. `KP-12`).
- Parse the issue key from that positional token. If it is present, use it directly. Do NOT ask the user for the issue key.
- Do not select an issue by guessing.
- If no issue key is supplied, ask the user for one. Do not guess.

## Inputs

Invoke with an issue key: `/kp-issue plan <issue-key>` (for example, `KP-12`). Do not select an issue by guessing. If no key is supplied, ask the user for one.

## Rules

Every confirmation gate in this workflow — discovery direction, an unknown planning context, each requirements/design/tasks approval, and the spec-backed final start decision — MUST use the agent's `ask_user_question` tool as one multiple-choice question. Put the recommended option first; its description MUST begin with `Recommended:` and explain why. Include an `Other` option that permits a user-provided answer. Treat Other, cancellation, no answer, and unrecognized answers as no approval; do not pass a confirmation gate without its explicit recognized approval response. The Path B direct handoff does not invoke implementation.

1. Use the available Kanpal MCP tools for issue reads, assignment, and status changes.
2. Call `kanpal_get_issue` with `{"key":"<issue-key>"}` and retain the returned issue `id` and full requirements/description.
3. This skill accepts only issues whose current status is `backlog`. If the issue is missing or has a different status, report its current state and stop without changing it.
4. All specification work must happen in a git worktree whose branch and directory name are exactly `<issue-key>`. Never write specification files in the main checkout.
5. Route all host detection, worktree lifecycle, and agent launch operations through the vendored `lib/host-runtime` adapter. Inspect every normalized JSON envelope. Missing adapter or `runtime: "unknown"` is a stop condition; never call host binaries directly as a fallback.
6. Preserve an existing assignee. If the issue is unassigned, self-assign before attempting the `todo` transition. Resolve the current agent with `kanpal_get_me`; do not ask the user to choose an assignee.
7. For spec-backed paths, do not move the issue to `todo` until the user has approved the discovery direction and the requirements, design, and tasks, and verification confirms all required files and approval metadata. For explicit Path B, follow the separate no-spec-needed handoff below.
8. Stop without advancing status when a clarification, user approval, generation, review gate, verification, or Kanpal operation fails. Report the exact blocker and the existing issue status.
9. For spec-backed paths, do not start implementation or invoke `kp-issue start <issue-key>` until the issue is verified in `todo` and the user explicitly selects Yes in the final question. For Path B, ask about `/kp-issue start <issue-key> --no-spec` only after the no-spec handoff is reported and final `todo` status is verified; invoke it only after an explicit recognized Yes answer.

## Workflow

### 1. Load and validate the issue

1. Call `kanpal_get_issue` with the issue key. Stop if it does not exist.
2. Confirm the returned status is `backlog`. If it is not, report the status and stop.
3. Read the full issue title, description, acceptance criteria, and related context. Treat those as the discovery input; do not silently invent requirements to fill gaps.
4. Resolve the repository root from the current Git checkout. Determine the default branch using `git symbolic-ref refs/remotes/origin/HEAD` and strip the remote prefix. If that ref is unavailable, inspect repository evidence for the default branch; ask the user when it cannot be established safely.

### 2. Create or locate the isolated worktree

Use only the runtime adapter at `<skill-directory>/lib/host-runtime`:

1. Run `bash <skill-directory>/lib/host-runtime detect` and inspect the JSON result. If `runtime` is `unknown` or the call fails, stop and report its error.
2. Run `bash <skill-directory>/lib/host-runtime worktree-lookup --issue <issue-key> --repo <main-checkout>`.
3. If an exact issue worktree exists, use its `worktree_path` and verify from Git that it is a linked worktree on branch `<issue-key>`.
4. If no worktree exists, check the main checkout's branch list. If branch `<issue-key>` already exists without a matching worktree, stop and report the stale branch; do not rename, delete, or reuse it implicitly.
5. Otherwise run `bash <skill-directory>/lib/host-runtime worktree-create --issue <issue-key> --base <default-branch> --repo <main-checkout>`. Use only the returned `data.worktree_path` and, when provided, `data.workspace_id`. Stop on any error or missing required field.
6. Verify both worktree conditions before continuing:
   - `git -C <worktree_path> rev-parse --git-dir` differs from `git -C <worktree_path> rev-parse --git-common-dir`.
   - `git -C <worktree_path> branch --show-current` equals `<issue-key>`.
7. Synchronize the CodeGraph index from the new worktree before continuing by running `sh <skill-directory>/scripts/codegraph-sync.sh "<worktree_path>"`. Preserve the script's exit status. If it fails, stop and report the failed command, its exit status, and the worktree path. Do not launch the planning agent.
8. Register the verified worktree and its human-managed subdirectories with zoxide, including when reusing a worktree after an interrupted attempt:

   ```bash
   bash <skill-directory>/scripts/zx-import.sh "<worktree_path>"
   ```

   This bundled port of dotbs `zx-import` prunes generated directories. If zoxide is unavailable, the scan fails, or any addition fails, stop and report the error and worktree path; do not launch the planning agent. After fixing the cause, rerun this skill to retry the import.

A failed worktree creation is a hard stop. Never continue in the main checkout.

### 3. Open the workspace and launch the planning agent

Before any launch, classify the caller context with the adapter's `planning-context` operation. For `herdr-tui`, pass the target workspace (`workspace_id` returned by `worktree-create`, or the exact match from `worktree-lookup`); for `herdr-desktop` and Tern, omit it. Tern proves `current` from the canonical issue worktree path and branch; it does not need a host workspace identity:

```bash
bash <skill-directory>/lib/host-runtime planning-context --issue <issue-key> --repo <main-checkout> --workspace <workspace-id>   # herdr-tui
bash <skill-directory>/lib/host-runtime planning-context --issue <issue-key> --repo <main-checkout>                              # herdr-desktop or tern
```

Route on `data.context` (any error envelope is a stop condition; report it and leave the issue status unchanged):

1. `current` — this verified session is the intended planning session (including the recursive case where a launched planning agent runs this skill again). Do NOT launch another planner; jump to Step 4 and continue planning here.
2. `external` — this invocation is from a different checkout. Launch a planning agent in the verified worktree as described below, always with `--no-reuse`.
3. `unknown` — the caller checkout matches the issue worktree but the host caller identity cannot be proven. Ask the operator with the agent's `ask_user_question` tool as one multiple-choice question: put **Continue planning here** first, with a description beginning `Recommended:` that explains the caller identity is uncertain and the operator must verify this is the intended session; include **Stop planning** and `Other` for user-provided input. Only an explicit recognized selection of **Continue planning here** advances to Step 4; any other, cancelled, unanswered, or unrecognized answer stops without launching and without changing issue status. Tern does not use this branch: its adapter returns `current` for the verified issue worktree and `external` for other checkouts.

1. For `herdr-tui`, use the `workspace_id` returned by `worktree-create` (or the exact match from `worktree-lookup`) and run the adapter's `agent-start` operation from the main checkout:

   ```bash
   bash <skill-directory>/lib/host-runtime agent-start --no-reuse --issue <issue-key> --workspace <workspace-id> --args "-a '/approval-mode act' '/skill:kp-issue plan <issue-key>'"
   ```

   Planning never reuses an idle agent: it cannot reliably target one before delivery, so `--no-reuse` is mandatory here and the adapter always launches fresh. The busy-pane fallback (splitting a sibling shell pane) remains available for the fresh launch. Read the actual agent/pane identifiers from the response.

2. For `herdr-desktop`, run the adapter from the worktree so the new background terminal starts at the correct working directory:

   ```bash
   git -C <worktree_path> rev-parse --show-toplevel
   ```

   Run the adapter from the worktree so the new background terminal starts at the correct directory:

   ```bash
   cd "<worktree_path>" && bash "<skill-directory>/lib/host-runtime" agent-start --no-reuse --issue <issue-key> --args "pi -a '/approval-mode act' '/skill:kp-issue plan <issue-key>'"
   ```

   Read the actual terminal/agent identifier from the response.

3. For `outside`, the adapter can create a Git worktree but cannot open a host workspace or start an agent (`NO_HOST_AGENT`). Stop and report the worktree path and limitation; do not generate specs outside a dedicated worktree or move the issue status.
4. If agent launch fails, report the returned error and leave the worktree/workspace available for inspection. Do not retry blindly.
5. Report the launch identifiers and return control to the planning agent. The agent continues this workflow from inside the worktree.

### 4. Revalidate the planning agent's worktree

When planning continues in the current session (Step 3 routed `current`, or `unknown` was explicitly confirmed), retrieve the issue again using `kanpal_get_issue`. Confirm it remains `backlog` and use the issue's latest description. Verify the linked-worktree and exact-branch checks from Step 2.6 inside the current checkout. If either fails, stop before reading or writing spec files.

This revalidation is mandatory on every entry — including re-entry by a launched planning agent invoking this skill again — and must complete before any specification file is written. If a planning-context lookup, launch, or delivery failed earlier, the issue status must never have advanced; failed or unknown outcomes are reported as-is and leave the issue untouched.

If the issue is unassigned, call `kanpal_get_me` and then `kanpal_assign_issue` with the issue `id` and the returned agent `id`. Preserve any existing assignee. If assignment fails, report it and stop before status transition; do not assign it to another person.

### 5. Run discovery and obtain direction approval

1. Load and follow the complete `kiro-discovery` skill. Pass the issue title, description, and acceptance criteria as the user's idea. Follow its metadata-only scan, action-path classification, relevant context loading, clarification, approach comparison, and file-writing instructions.
2. For Path C, D, or E, present the path and proposed direction/decomposition to the user and get explicit approval before proceeding. Use the agent's `ask_user_question` tool as one multiple-choice question: put the recommended direction first with a description beginning `Recommended:` that explains why; include an option to request a revision, an option to cancel, and `Other` for user-provided input. Incorporate requested revisions and repeat the same structured question until the user explicitly selects the recommended direction. Other, cancellation, no answer, or an unrecognized answer does not approve the direction. Although standalone `kiro-discovery` suggests a next command and stops, this issue-planning workflow continues into spec initialization and generation after the user approves the discovery direction.
3. For Path A, follow `kiro-discovery`'s recommendation and update the existing spec through the applicable approval path; do not create a duplicate spec. For Path B, use only the explicit no-spec-needed handoff below. Do not treat a missing or unclear discovery result as Path B.
4. For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md` (and `.kiro/steering/roadmap.md` for multi-spec paths) written by discovery as the source for the next phase. Verify discovery files exist and read them back before continuing. Path B does not create a brief, roadmap, or spec.
5. If the issue's spec is still located under `docs/specs/<feature>/`, move it into the issue worktree's `.kiro/specs/` directory before use: run `git mv docs/specs/<feature> .kiro/specs/<feature>` (preserving the folder name) and apply the same move for any matching `docs/steering/` files. If the `git mv` fails or the destination already exists, stop and report the error; do not continue planning from the legacy `docs/specs/` path. When no `docs/specs/` spec exists for the issue, proceed with `.kiro/specs/` without error.

### No-spec-needed handoff

This path applies only when discovery explicitly identifies Path B and states that no specification is needed. Do not use it for Path A, C, D, or E, or when the discovery result is missing, failed, or ambiguous.

- Before advertising `/kp-issue start <issue-key> --no-spec`, verify that the implementation baseline supports that command. If it does not, stop and report the missing dependency; do not claim that the direct handoff is supported.
- Do not initialize a spec or require `brief.md`, `spec.json`, `requirements.md`, `design.md`, `tasks.md`, or requirements/design/tasks approval metadata for Path B.
- Preserve the existing assignee. If the issue is unassigned, self-assign before the status transition using the current agent resolved through `kanpal_get_me`.
- In the final planning report, identify the explicit Path B result, state that no specification was created, include the discovery rationale, label the outcome as a direct implementation handoff, and state the verified final issue status.
- If discovery is missing, fails, or does not explicitly state that no spec is needed, stop without advancing issue status and report the actual issue status.
- After the Path B issue is verified in `todo`, report the direct implementation handoff with the no-spec outcome and discovery rationale before asking the start question.

### 6. Generate and get approval for the specification

Skip this phase for the explicit Path B no-spec-needed handoff. For each spec-backed path, follow the matching Kiro skills in order. Never use an automatic `-y` or `--auto` option because this workflow requires user approval at each phase.

1. **Initialize:** Use `kiro-spec-init` for each new spec identified by discovery. For existing specs, follow the applicable update path without creating a duplicate spec. Verify each spec directory has a valid `spec.json` and the needed discovery brief.
2. **Requirements:** Use `kiro-spec-requirements`. Wait for its review gate to pass and for `requirements.md` to be written. Present the requirements summary and ask with the agent's `ask_user_question` tool as one multiple-choice question: put **Approve requirements** first, with a description beginning `Recommended:` and explaining that approval authorizes the next phase; include **Request changes**, **Reject**, and `Other` for user-provided input. Revise and repeat when changes are requested. Only an explicit **Approve requirements** answer records `approvals.requirements.approved: true`; all other, cancelled, unanswered, or unrecognized answers leave it unapproved and stop advancement.
3. **Design:** After requirements approval, use `kiro-spec-design` without `-y`. Wait for its design review gate and finalized `design.md`/`research.md`. For each required spec, invoke `kiro-validate-loop -t design -s <spec-identifier>` to review and automatically address design issues. Validation must complete successfully before asking for design approval; if it fails, stop this workflow without recording design approval or advancing issue status. Present the design summary and ask with the agent's `ask_user_question` tool as one multiple-choice question: put **Approve design** first, with a description beginning `Recommended:` and explaining that approval authorizes the next phase; include **Request changes**, **Reject**, and `Other` for user-provided input. Revise and repeat when changes are requested. Only an explicit **Approve design** answer records `approvals.design.approved: true`; all other, cancelled, unanswered, or unrecognized answers leave it unapproved and stop advancement.
4. **Tasks:** After requirements and design approval, use `kiro-spec-tasks` without `-y`. For each required spec, invoke `kiro-validate-loop -t task -s <spec-identifier>` after task generation to review and automatically address generated task-graph issues. Validation must complete successfully before asking for task approval; if it fails, stop this workflow without recording task approval or advancing issue status. Wait for both task review gates and finalized `tasks.md`. Present the task summary and ask with the agent's `ask_user_question` tool as one multiple-choice question: put **Approve tasks** first, with a description beginning `Recommended:` and explaining that approval authorizes status advancement after verification; include **Request changes**, **Reject**, and `Other` for user-provided input. Revise and repeat when changes are requested. Only an explicit **Approve tasks** answer records `approvals.tasks.approved: true`; all other, cancelled, unanswered, or unrecognized answers leave it unapproved and stop advancement.
5. For Path D or E, complete this sequence for every new spec required for the issue, in dependency order. Do not advance the issue while any required spec is pending or unapproved.
6. If a Kiro skill stops for an ambiguity or reports a failed gate, resolve it with the user and rerun the relevant phase. Do not write around a failed gate or mark an approval yourself.

### 7. Verify files and approvals

Before changing issue status, inspect the worktree directly and verify the applicable path.

For spec-backed paths, verify every spec required by the approved discovery:
- `brief.md` exists for each new spec created by discovery under `.kiro/specs/<feature>/` (and roadmap exists for Path D/E when required under `.kiro/steering/`).
- `spec.json`, `requirements.md`, `design.md`, and `tasks.md` all exist under `.kiro/specs/<feature>/` and are readable.
- `spec.json` has `approvals.requirements.generated: true` and `approved: true`, `approvals.design.generated: true` and `approved: true`, and `approvals.tasks.generated: true` and `approved: true`.
- The spec metadata phase indicates tasks are generated (or a later valid phase).
- Requirements, design, and task review gates completed; task coverage and sanity review passed.
- All spec files are inside the issue worktree. No spec document was written into the main checkout.

For Path B, verify the retained discovery result explicitly says no specification is needed and includes a rationale. Do not require spec files or approval metadata for this path.

Use fresh filesystem/Git and issue-state evidence. If any applicable check fails, keep the issue in `backlog`, report the exact blocker, and stop.

### 8. Move the issue to todo and report

1. Retrieve the issue again with `kanpal_get_issue` and confirm its `id` and current status are still `backlog`.
2. Call `kanpal_update_issue` with `{"id":"<issue-id>","status":"todo"}`. If Kanpal rejects the transition, diagnose the returned constraint (for example, assignment), address only that constraint, then retry once with fresh state. Do not repeat an unchanged failing request.
3. Call `kanpal_get_issue` again to verify the final status is `todo`.
4. Report a concise completion summary with the issue key, final status, issue worktree/branch, and the applicable handoff evidence. For spec-backed paths, include every generated spec path and approvals verified. For Path B, include the no-spec discovery rationale and label the result as a direct implementation handoff. If status verification fails, state that the issue was not verified as `todo` and show its actual status.
5. For Path B, only after the no-spec handoff report and successful final `todo` verification, ask with the agent's `ask_user_question` tool as one multiple-choice question: “Do you want to run `/kp-issue start <issue-key> --no-spec`?” Put **Yes** first with a description beginning `Recommended:` and explaining that the verified no-spec handoff is ready for implementation; include **No** and `Other` for user-provided input. Do not ask this question if the transition or final status verification fails. Only an explicit recognized **Yes** answer invokes `/kp-issue start <issue-key> --no-spec`. No, Other, cancellation, no answer, tool failure, or an unrecognized answer does not start implementation and leaves it available for later.
6. For spec-backed paths only, after `todo` is verified, ask with the agent's `ask_user_question` tool as one multiple-choice question: “Do you want to proceed with `/kp-issue start <issue-key>`?” Put **Yes** first with a description beginning `Recommended:` and explaining that implementation can begin now that the specification is verified; include **No** to leave implementation for later and `Other` for user-provided input. Only an explicit recognized **Yes** answer invokes `kp-issue start <issue-key>`. No, Other, cancellation, no answer, tool failure, or an unrecognized answer does not start implementation and leaves it available for later.

   If the question is cancelled, unanswered, or the tool is unavailable, do not invoke `kp-issue start`; report that the user can run it manually later.
