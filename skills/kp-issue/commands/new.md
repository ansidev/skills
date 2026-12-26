# Kanpal Issue Creation

This skill enables the creation of new issues in the Kanpal tracking system.

## Arguments

Invocation: `/kp-issue new <inputs>`

## Rules

1. MUST use available tools from `kanpal` MCP.
2. Respond to the user in English only, regardless of the language the user writes in.
2. NEVER implement a issue in the main working tree. Implementation MUST happen in a separate git worktree. The worktree is created by skill `kp-issue plan`; host lifecycle work is selected through the vendored host-runtime adapter at `<skill-directory>/lib/host-runtime`, which reports `herdr-tui`, `herdr-desktop`, `outside`, or `unknown`. An `unknown` runtime is a stop condition; it must never trigger a fallback host command.
3. ONLY create issue, NEVER start implementation without user's confirmation.

## Inputs

1. Default inputs for the new issue:
  - status = "backlog".

2. Required inputs

  - Project prefix

## Workflow

1. Read the user prompt.
2. Use skill `kiro-spec-tasks` to split requirements into smaller issues, and evaluate the priority for each issue and their dependencies.
3. Try to extract the project prefix from the user prompt. If you cannot get them, ask user.
4. Call tool `kanpal_get_project` with parameter `{"prefix": "<project-prefix>"}`, then get project ID from field `id`. If the project is not found, stop and inform user.
5. Build the complete issue draft from the collected information: title, description, priority, and dependencies. Before requesting confirmation, you MUST render/print the full draft to the user so the content can be reviewed accurately. Do not ask for confirmation without showing the draft.
6. Request confirmation using the agent's `ask_user_question` tool as one multiple-choice question. Put "Confirm" first with a description beginning `Recommended:` and explaining that it creates the reviewed draft; follow with "Revise draft" to let the user adjust the draft, "Cancel" to abort, and `Other` for a user-provided answer. The question must include the draft content. Handle the choice:
   - If "Confirm": proceed to create the issue.
   - If "Revise draft": update the draft per the user's feedback, re-render it, and ask again.
   - If "Cancel": stop and take no creation action.
   - Any Other, cancelled, unanswered, invalid, or failed answer: do not create the issue; ask for clarification or stop with no creation action.
7. NEVER create the new issue without the user's confirmation obtained through `ask_user_question` as above. Once you collect all information, you MUST ask user for confirmation before creation.
8. Once the user confirms the information of the new issue:
   1. **Create the issue** by using the `kanpal_create_issue` tool.
   2. **Set issue dependencies** by using the `kanpal_add_dependency` tool.
9. **Confirm and Report**: Once the tool returns a successful response, extract the resulting issue ID and report it clearly to the user. Example response: "The issue X has been created."
10. **Post-Creation Exit Gate (MANDATORY)**: After reporting the created issue key, the assistant MUST request a separate implementation decision using ONLY the agent's `ask_user_question` tool — ordinary response prose asking "want to start implementation?" is explicitly NON-COMPLIANT. Use one multiple-choice question with the recommended option first; its description must begin with `Recommended:` and explain why planning is the safe next step. Include an `Other` option for a user-provided answer. Offer "Start planning" to begin `kp-issue plan <issue-key>` (`kp-issue plan` prepares the specification in the isolated worktree; `kp-issue start <issue-key>` implements there only once the user approves) and "Not now" to leave the issue in its created state. Wait for this specific question's result. Confirmation of issue creation, a prior request, general action approval, automatic approval, a freeform answer, or any unrecognized answer is not an answer selecting `Start planning`. Implementation must NOT start without an explicit structured answer from this `ask_user_question` call selecting `Start planning`. A negative ("Not now"), declined, blank, unanswered, invalid, or failed decision leaves the new issue unchanged and does NOT start a worktree, invoke `kp-issue start`, or call any host binary. If the question tool is unavailable or fails, report that the issue was created and stop.
11. **Handle the Decision**:
   - If the user explicitly selects "Start planning" via the structured `ask_user_question` answer, invoke skill `kp-issue plan <issue-key>` (the skill sets up the isolated worktree environment through the host-runtime adapter, so all implementation work happens in the worktree, never in the current working tree). Do not call host commands from this skill.
   - For any other outcome, including "Not now", a decline, no answer, or a tool error, leave the issue in its created state and take no implementation action (no worktree, no `kp-issue plan`).
12. If issue creation fails, surface the failure and do not claim that a issue was created or begin implementation.
