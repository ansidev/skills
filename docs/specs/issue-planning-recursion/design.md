# Design: issue-planning-recursion

## Overview

Route planning entry before any host launch. Verify the issue worktree against the intended repository and branch; then distinguish a verified current context, a verified external context, and an unknown context. The host adapter owns host evidence and diagnostics; the planning skill owns the decision and user interaction.

## Goals and Non-Goals

Prevent recursive launches in Herdr TUI and Desktop, keep external launches working, and preserve failure diagnostics. Do not change Kanpal approval gates, implement the issue being planned, or introduce a new host runtime.

## Boundary Commitments

- **Owned**: planning entry and re-entry; runtime context evidence; launch and reuse handling needed by planning; diagnostic parity for applicable adapters; tests and adapter documentation.
- **Out of Boundary**: unrelated host lifecycle behavior and existing issue approval or implementation workflows.
- **Allowed Dependencies**: planning skill → bundled host-runtime CLI → Git and existing Herdr TUI/Desktop interfaces. Shared adapter behavior is vendored into dependent skills; tests exercise each shipped copy.
- **Revalidation Triggers**: changes to host caller identity, workspace lookup, launch or prompt contracts, diagnostic policy, worktree path rules, or adapter vendoring require updating affected contract tests and planning guidance.

## Architecture

```mermaid
flowchart TD
    Entry[Planning entry] --> Verify[Verify issue worktree]
    Verify --> Context[Inspect caller context]
    Context -->|verified current| Continue[Revalidate and plan]
    Context -->|verified external| Launch[Launch planner]
    Context -->|unknown| Confirm[Ask operator]
    Confirm -->|confirmed current| Continue
    Confirm -->|declined or unanswered| Stop[Stop]
    Launch -->|failure or unknown| Stop
    Launch -->|success| Handoff[Hand off to launched planner]
    Handoff --> Continue
```

The caller's Git common directory and exact branch must match the worktree returned for the intended repository; the path basename must meet the existing issue-key requirement. A branch or cwd match alone is not host-session evidence. An entry outside the target checkout is external; a matching checkout with no reliable caller identity is unknown. Under unknown, request explicit confirmation that this session is the intended planning session. Declined, cancelled or unanswered confirmation stops without launching or changing status.

For TUI, use a caller pane identity and current-pane evidence only when the adapter can match it to the workspace returned for the verified worktree. Missing or inconsistent evidence yields unknown. For Desktop, a running server, a labeled terminal or matching cwd cannot identify the caller; absent a proven caller identity, use the explicit confirmation path. The confirmation is scoped to this invocation and issue, not a persistent or inherited authorization. All routes that continue must perform the existing issue and Git checks again before writing specifications.

## File Structure Plan

- `skills/kp-issue-plan/SKILL.md`: entry routing, operator confirmation, launch and revalidation workflow.
- `skills/lib/host-runtime.sh` and `skills/lib/host-runtime`: canonical caller-context and planning launch contracts and diagnostic handling.
- `skills/kp-issue-plan/lib/host-runtime.sh`, `skills/kp-issue-start/lib/host-runtime.sh`, `skills/kp-issue-finish/lib/host-runtime.sh`: self-contained vendored runtime copies, preserving their supported operations while aligning shared diagnostic behavior.
- `docs/host-runtime.md`: context, launch, reuse, diagnostic and error contracts.
- `tests/test_host_runtime.py`: canonical and vendored CLI contract tests with stubbed hosts and real Git fixtures.
- `tests/test_issue_skills.py`: planning routing and launch failure safety checks, using an executable decision helper if needed to test the entry contract.

## Components and Interfaces

### Runtime context

Add `planning-context --issue K --repo P --workspace W` to the existing adapter interface. `--workspace` is required for TUI when known and omitted for Desktop. Return the existing JSON envelope with `data.context` one of `current`, `external`, `unknown`, plus the verified `worktree_path` and a short reason. A failed lookup or mismatched repository identity returns an error envelope, never `current`. For TUI, `current` requires an exact caller pane to target workspace match. Desktop matching checkout returns `unknown` unless an independently verified caller identity is available. A checkout outside the target returns `external` only after target verification. Workspace lookup and the Git helper must run against the requested repository, and paths must be canonicalized before comparison.

### Planning launch and reuse

Add an explicit `--no-reuse` option to `agent-start`, retaining its existing default for other callers. Planning passes this option until an adapter can return an exact, addressable reuse target and a confirmed prompt result. If reuse is supported for planning in future, target the returned identity, deliver once, and treat failure or unknown delivery as a stop; do not launch a fallback after an uncertain delivery. TUI busy-pane fallback remains available for a fresh launch. Desktop continues to launch through the existing adapter. A successful host response is required before control is handed to a new planner; no failure changes issue status.

### Diagnostics

Keep `hr_diagnostic` as the shared redaction and bounded-output policy. Apply it to underlying command output in failure envelopes for applicable host operations, including TUI initial launch, split and fallback launch and Desktop launch. Preserve the original exit status and capture output without negated-assignment loss. Reconcile bundled copies with canonical shared behavior while retaining any intentional skill-specific operations. Avoid raw secrets or unbounded output.

## Requirements Traceability

| IDs | Design coverage |
| --- | --- |
| 1.1, 1.2, 1.3, 1.4 | Entry routing, current context evidence, explicit confirmation and revalidation |
| 2.1, 2.2, 2.3, 2.4, 2.5 | External launch, no-reuse default for planning, exact target and single-delivery rule if reuse is enabled |
| 3.1, 3.2, 3.3, 3.4 | Shared diagnostic policy and bundled adapter parity |
| 4.1, 4.2, 4.3 | Stop on failure or unknown outcomes; preserve workflow gates |
| 5.1, 5.2, 5.3 | Verification matrix below |

## Verification and Rollout

Use temporary Git repositories with distinct common directories, matching and nonmatching branches, and directory-name mismatch. Stub both hosts to cover current, external and unknown context, incorrect workspace, manual confirmation and cancellation, recursive invocation, disabled reuse, fallback, and host failures. Test every vendored CLI for bounded and redacted diagnostics with representative secrets and long output. Verify the issue status remains unchanged for launch, prompt and context failures. Preserve existing runtime contract tests and run the full Python suite. Manual host validation in both runtimes supplements stubs; record any host unavailable for testing rather than claiming live coverage.

Existing adapter consumers retain default `agent-start` behavior. Deploy bundled copies and canonical updates together; no persistent data migration is required. The project has no core steering documents, and design and research templates were unavailable; this document uses the skill's inline fallback.
