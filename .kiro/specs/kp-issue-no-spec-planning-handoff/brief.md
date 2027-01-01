# Brief: kp-issue-no-spec-planning-handoff

## Problem
People planning simple issues through `kp-issue plan` can receive an explicit discovery result that no specification is needed. The workflow needs to complete that handoff and give the issue owner a clear, explicit choice to start implementation.

## Current State
`kiro-discovery` classifies simple bugs, configuration changes, and small refactors as Path B and recommends direct implementation. `kp-issue plan` currently reports a direct handoff without asking whether to start. ASK-61 provides `/kp-issue start <issue-key> --no-spec`; the default start mode still requires approved requirements, design, and tasks.

## Desired Outcome
When discovery explicitly reports that no specification is needed, planning records that result, verifies the issue in `todo`, and asks whether to run `/kp-issue start <issue-key> --no-spec`. Only an explicit Yes invokes the command. No, cancellation, no answer, or an invalid answer leaves implementation available for later. Issues that need a specification continue through the existing approval flow and retain the existing start question.

## Approach
Extend the existing Path B handoff with a structured Yes/No start decision after the issue's `todo` status is verified. Keep the supported `--no-spec` command, preserve fail-closed behavior for missing or ambiguous discovery, and leave the spec-backed route unchanged.

## Scope
- **In**: No-spec discovery outcome handling in `kp-issue plan`; the opt-in start question and explicit Yes behavior; verified status and final reporting; synchronized workflow assertions.
- **Out**: Changing `kp-issue start` implementation or argument contract; starting implementation without explicit Yes; changing discovery classification; changing spec-backed approval gates.

## Boundary Candidates
- Discovery outcome recognition and branch selection.
- Issue status verification and the opt-in implementation handoff.
- Copy and assertion consistency for the planning workflow.

## Out of Boundary
- Generating a partial or synthetic specification for Path B.
- Changing when `kiro-discovery` selects Path B.
- Changing how the existing `--no-spec` start mode implements work.

## Upstream / Downstream
- **Upstream**: `kiro-discovery` Path B result; Kanpal issue state and assignment.
- **Downstream**: ASK-61's `/kp-issue start <issue-key> --no-spec` mode; the existing approved-spec `kp-issue start` path.

## Existing Spec Touchpoints
- **Extends**: `kp-issue-no-spec-planning-handoff`.
- **Adjacent**: `issue-planning-recursion`; `kp-issue` plan and start workflows.

## Constraints
All specification work stays in the `ASK-65` linked worktree. The no-spec branch is entered only for an explicit Path B result. The start prompt follows verified `todo` status, and only explicit Yes invokes the supported `--no-spec` command. Spec-backed issues retain their existing approved requirements/design/tasks gates and start prompt.
