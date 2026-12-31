# Brief: kp-issue-no-spec-planning-handoff

## Problem
People planning simple issues through `kp-issue plan` can receive an explicit discovery result that no specification is needed. The workflow currently has no supported completion path for that result, leaving the planning handoff unclear.

## Current State
`kiro-discovery` classifies simple bugs, configuration changes, and small refactors as Path B and recommends direct implementation. The `kp-issue plan` workflow is built around generating and approving requirements, design, and tasks before moving an issue to `todo`. ASK-61 adds an optional `--no-spec` mode to `kp-issue start`; its default mode still requires approved requirements, design, and tasks.

## Desired Outcome
When discovery explicitly reports that no specification is needed, planning records that result, completes the agreed direct implementation handoff, and reports it clearly. Issues that need a specification continue through the existing requirements, design, tasks, approval, and status flow.

## Approach
Add an explicit no-spec-needed branch in planning. For that branch, preserve the issue assignment, record the discovery rationale and direct implementation handoff, move the issue to `todo`, and report `/kp-issue start <issue-key> --no-spec` as the supported next command. Do not invoke the command automatically or treat an absent or failed discovery result as approval for this branch. Keep the spec-backed start prompt and default approved-spec gate unchanged.

## Scope
- **In**: No-spec discovery outcome handling in `kp-issue plan`; explicit status and handoff reporting; synchronized workflow copies and assertions.
- **Out**: Changing the implementation or argument contract of `kp-issue start`; automatically invoking `/kp-issue start`; changes to the spec-based planning path or its approval gates; implementation of the issue being planned.

## Boundary Candidates
- Discovery outcome recognition and branch selection.
- Issue status and direct implementation handoff reporting.
- Copy and assertion consistency for the planning workflow.

## Out of Boundary
- Generating a partial or synthetic specification for Path B.
- Automatically starting implementation without an approved spec.
- Changing when `kiro-discovery` selects Path B.

## Upstream / Downstream
- **Upstream**: `kiro-discovery` Path B result; Kanpal issue state and assignment.
- **Downstream**: Direct implementation through ASK-61's `/kp-issue start <issue-key> --no-spec` mode; the existing approved-spec `kp-issue start` path.

## Existing Spec Touchpoints
- **Extends**: None. The existing `issue-planning-recursion` spec covers verified context and launch behavior and keeps its current approval contract.
- **Adjacent**: `issue-planning-recursion`; `kp-issue` plan and start workflows.

## Constraints
All specification work stays in the `ASK-54` linked worktree. The no-spec branch must be entered only for an explicit Path B result. Spec-backed issues retain their existing approved requirements/design/tasks gates. The final no-spec handoff is verified in `todo` and reports ASK-61's `kp-issue start <issue-key> --no-spec` command without invoking it.
