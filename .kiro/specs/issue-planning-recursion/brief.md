# Brief: issue-planning-recursion

## Problem

Agents planning Kanpal issues can launch additional planning sessions from an existing issue worktree, including recursively in Herdr Desktop. In Herdr TUI, a busy-pane fallback can fail while a missing diagnostic helper hides the underlying error, making the failure difficult to investigate.

## Current State

`kp-issue-plan` launches the same skill before describing the launched agent's revalidation path. The adapter detects hosts and locates worktrees, but matching a Git branch alone does not prove the caller's host session. Vendored adapter copies call an undefined `hr_diagnostic`, and their behavior has diverged from the canonical shared adapter. The TUI adapter can also reuse an idle agent without delivering the requested planning instruction.

## Desired Outcome

An invocation already running in the verified issue worktree and appropriate workspace or session continues planning without launching a child. External invocations still launch as intended. Failed host operations preserve actionable, appropriately bounded and redacted diagnostics, and a failed launch never advances issue status.

## Approach

Use verified Git worktree and trustworthy host-context evidence to make an explicit entry decision before launch, then revalidate before planning. Define safe behavior when caller identity is unavailable, especially for Desktop, without assuming that a running host server identifies the caller. Correct the shared diagnostic behavior and reconcile applicable vendored copies. Specify how an idle reused agent receives the planning instruction and how duplicate delivery is avoided.

## Scope

- **In**: Planning entry and re-entry; current versus external context in Herdr TUI and Desktop; launch, reuse and busy-pane fallback; diagnostic preservation and consistent vendored adapters; verification of failed-launch status behavior.
- **Out**: Implementation of the issue during planning, changing unrelated Kanpal workflow semantics, or adding another host runtime.

## Boundary Candidates

- Planning workflow: verified entry routing, revalidation and instruction delivery.
- Host-runtime adapter: context evidence, host operations and error envelopes shared by dependent skills.

## Out of Boundary

- Identifying the original fallback failure without preserved evidence.
- Replacing host infrastructure or weakening existing worktree and approval gates.

## Upstream / Downstream

- **Upstream**: Git worktree identity, Kanpal status and assignment, Herdr runtime capabilities, and the existing host-runtime contract.
- **Downstream**: `kp-issue-plan` and other skills that vendor host-runtime; planning and adapter tests.

## Existing Spec Touchpoints

- **Extends**: Existing host-runtime and issue-planning behavior; the separately named existing `docs/specs/ASK-4/` describes different work and is preserved.
- **Adjacent**: `kp-issue-start` and `kp-issue-finish` adapter copies and their existing behavior.

## Constraints

Keep the issue in backlog until all required reviews and explicit approvals pass. All specification files belong in the verified issue worktree. Verify exact branch and repository identity; do not treat directory or branch names alone as proof of the current host session. Resolve the existing issue-key directory requirement versus configurable worktree paths explicitly in design. Test both runtimes, current and external entry, reuse, fallback and failed-launch reporting against applicable bundled adapters.
