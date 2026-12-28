# Requirements: issue-planning-recursion

## Project Description

Kanpal issue-planning agents in Herdr TUI and Desktop can recursively launch child planners from an existing issue worktree, while missing adapter diagnostics obscure host failures. Continue planning in a verified appropriate context, preserve intended external launches, and report actionable host errors consistently.

## Scope

This work covers planning entry, host launch and reuse, host failure diagnostics, and the consistency of applicable bundled adapters. It does not change the required issue approval gates or implement the issue being planned.

## Requirement 1: Continue planning in the verified context

1.1 When planning is invoked in the verified issue worktree and the appropriate current workspace or session is verified, the planning workflow shall continue with issue and worktree revalidation without launching another planner.

1.2 When a launched planning agent invokes the planning workflow again in that verified context, the planning workflow shall continue without launching another planner.

1.3 If the current checkout matches the issue worktree but the current workspace or session cannot be verified, the planning workflow shall stop, report the ambiguity, and allow the operator to explicitly confirm the current session before continuing.

1.4 When planning continues in the current session, the planning workflow shall re-read the issue and verify its backlog status and the linked worktree and exact issue branch before writing specification files.

## Requirement 2: Launch from other contexts

2.1 When planning is invoked outside the verified issue worktree and a supported host launch is available, the planning workflow shall launch a planner in the verified issue worktree.

2.2 When a host reuses an existing idle agent for planning, the planning workflow shall deliver the planning instruction to that agent.

2.3 When a planning instruction has been delivered to a reused agent, the planning workflow shall avoid delivering the same instruction a second time for that launch attempt.

2.4 If an idle agent cannot be reliably targeted before instruction delivery, the planning workflow shall skip reuse and attempt a fresh launch.

2.5 If instruction delivery to a reused agent fails or its outcome is unknown, the planning workflow shall report that outcome without claiming launch success or retrying the instruction blindly.

## Requirement 3: Report host failures

3.1 If a host operation fails and supplies diagnostic output, the host runtime shall include actionable underlying failure details in its reported error.

3.2 If the initial planning launch cannot use a busy pane and the fallback launch fails, the host runtime shall report the fallback failure details.

3.3 When reporting host diagnostics, the host runtime shall redact sensitive content and bound diagnostic output according to the existing shared runtime policy.

3.4 When an applicable bundled adapter reports a host operation failure, the adapter shall preserve the same diagnostic guarantees as the shared runtime.

## Requirement 4: Preserve workflow safety

4.1 If planning agent launch or instruction delivery fails or its outcome is unknown, the planning workflow shall leave the issue status unchanged.

4.2 If required worktree, issue status, or approval verification fails, the planning workflow shall stop before advancing the issue.

4.3 When planning completes, the planning workflow shall retain the existing explicit discovery, requirements, design, and task approval gates before moving the issue to todo.

## Requirement 5: Verify supported scenarios

5.1 The verification suite shall exercise current-context and external-context planning entry for Herdr TUI and Herdr Desktop.

5.2 The verification suite shall exercise recursive re-entry, idle-agent reuse, busy-pane fallback, unknown session identity, and failed-launch status preservation.

5.3 The verification suite shall exercise diagnostic reporting for applicable shared and bundled adapter copies.
