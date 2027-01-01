# Technical Design: OMP Goal Launch for kp-issue

## Overview
`kp-issue start` will select its implementation handoff using the authenticated coding-agent runtime before any managed-host agent bootstrap. An OMP agent will start a fresh OMP goal session from the verified issue worktree and bypass the existing host-managed Pi launch; other agents will keep the existing spec-backed and direct-mode handoffs.

The change stays within the issue start workflow and its corresponding contract tests. It does not change host UI detection or worktree lifecycle behavior.

### Goals
- Launch OMP with the complete ASK issue-specific goal under the OMP coding-agent runtime.
- Preserve existing launch behavior for non-OMP runtimes.
- Keep issue, assignment, status, worktree, validation, and commit gates in force.

### Non-Goals
- Generalize the host adapter to manage arbitrary coding-agent binaries.
- Replace the existing launch paths for Pi or other supported agents.
- Change issue lifecycle policy or implementation scope.

## Boundary Commitments

### This Spec Owns
- Coding-agent runtime selection before the start workflow's managed-host agent bootstrap.
- OMP goal construction and launch from the existing issue worktree, bypassing host-managed Pi startup for OMP.
- Tern-hosted Pi sessions continue inline through the existing worktree gate and selected handoff; the unsupported Tern agent-start operation is not invoked.
- Contract checks for the OMP and non-OMP paths.

### Out of Boundary
- Host UI detection and host worktree/workspace operations in `lib/host-runtime.sh`.
- Kanpal status transitions, assignment rules, and issue content.
- OMP CLI internals and installation.
- Supplemental workflow diagrams and dependency overview documentation outside the `start` command contract.

### Allowed Dependencies
- `kanpal_get_me` for the authenticated current agent's runtime configuration and agent ID.
- `kanpal_list_agent_runtimes` to verify non-custom runtime types against Kanpal's registered built-in runtimes.
- Existing `kp-issue start` issue and worktree gates.
- The installed `omp` executable for an OMP agent.
- Existing Kiro and `/goal` handoffs for non-OMP agents.

### Revalidation Triggers
- A change to the Kanpal current-agent runtime configuration or built-in runtime registry contract.
- A change to OMP's `--goal` or `--auto-approve` CLI behavior.
- A change to the issue worktree gate or the spec-backed/no-spec handoff contract.
- A change that adds Tern host agent-start support; revalidate whether the inline Pi route should remain selected.

## Architecture

### Existing Architecture Analysis
The `start` command owns issue mode selection and handoff instructions. The host-runtime adapter detects and operates host UI integrations; its Herdr TUI `agent-start` operation is hard-coded to `--kind pi`, and the managed Desktop examples invoke Pi. It cannot start OMP. Kanpal's current OMP agent is configured as a custom runtime with `runtime.name == "OMP"` and a command ending in `omp`; OMP is not in Kanpal's built-in runtime registry. Therefore `start` must read the authenticated runtime configuration before host bootstrap: an exact OMP custom runtime skips managed Pi startup and invokes OMP from the verified worktree. Registered built-in runtimes and complete non-OMP custom runtimes retain the existing host and handoff behavior. The host adapter remains unchanged.

### Architecture Pattern & Boundary Map
**Selected pattern:** A narrow runtime-specific branch in the existing start workflow. After issue lookup and exact worktree lookup, the workflow always calls `kanpal_get_me`, even when the issue already has an assignee, and reads the authenticated runtime configuration before any assignment, status transition, or managed-host agent-start step. The same returned agent ID is used if self-assignment is needed. The OMP path is selected only when `runtime.type == "custom"` and `runtime.name == "OMP"`; the runtime command is launch configuration, not the identity signal. A built-in runtime type is known when it appears in `kanpal_list_agent_runtimes`; a custom non-OMP runtime is known when its configured name and command are non-empty. Those known non-OMP identities preserve the current host and handoff behavior. A failed lookup, missing/empty identity, malformed custom runtime, or unregistered built-in type stops before assignment, status mutation, or agent startup.

For OMP, the workflow skips the managed-host Pi bootstrap, validates the existing issue worktree, builds a goal from the validated issue and selected handoff mode, and runs `omp --auto-approve --goal` with the working directory set to that worktree. The approved spec-backed mode points OMP to the approved spec and ordered tasks; the no-spec mode supplies the issue description and acceptance criteria. Both include the issue key and the instruction to remain in the linked issue worktree.

```mermaid
flowchart TD
    Start[Start issue workflow] --> Lookup[Validate issue and find exact worktree]
    Lookup --> Identity[Read authenticated agent runtime]
    Identity --> IsOmp{Custom runtime name is OMP}
    IsOmp -->|Yes| OmpGate[Skip managed Pi bootstrap and pass worktree gate]
    OmpGate --> Goal[Build issue specific goal]
    Goal --> Launch[Run omp goal mode in issue worktree]
    IsOmp -->|No| Existing[Use existing managed host and handoff path]
```

**Existing patterns preserved:** Issue lookup, self-assignment, status transition, worktree enforcement, issue comment, validation, commit, and non-OMP handoffs remain owned by `start`. Herdr TUI and Desktop keep managed Pi startup. Tern-hosted Pi sessions use the existing worktree gate and handoff in the current Pi session because Tern's adapter refuses `agent-start`.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| CLI/workflow | Markdown skill workflow | Selects the launch path and composes the goal | No new application framework |
| Agent identity | Kanpal MCP `kanpal_get_me` and `kanpal_list_agent_runtimes` | Identifies the authenticated current coding agent and verifies built-in runtime types | OMP is the configured `custom` runtime with exact name `OMP` |
| Runtime | OMP CLI | Starts interactive goal mode and auto-approves tool calls | Existing CLI; local help reports `--goal` and `--auto-approve` |
| Validation | Python `unittest` contract tests | Checks documented branches and goal contents | Follows current repository pattern |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/start.md` — add the OMP runtime branch, mode-specific goal contents, and keep existing non-OMP handoffs.
- `tests/test_issue_skills.py` — assert runtime-specific OMP goal behavior and existing non-OMP launch behavior.

No shared host adapter file changes are planned.

## System Flows

1. `kp-issue start` validates the issue and locates the exact linked worktree.
2. It always calls `kanpal_get_me` and reads the authenticated runtime configuration, even when the issue already has an assignee. If self-assignment is needed, it uses the agent ID from this response.
3. It selects OMP only for `runtime.type == "custom"` with exact `runtime.name == "OMP"` and a configured command. A built-in runtime type must appear in `kanpal_list_agent_runtimes`; a custom non-OMP identity must have a non-empty name and command.
4. If runtime identity is unavailable, malformed, unregistered, or cannot be checked because the runtime registry call fails, it stops before assignment, status mutation, or agent startup.
5. It assigns the issue if needed and applies the existing `todo` to `in-progress` transition.
6. For the OMP identity, it skips managed-host Pi startup, passes the existing worktree gate, builds a goal containing the issue key, mode-specific approved scope, and worktree constraint, then runs the configured OMP executable with `--auto-approve --goal "<precise goal>"` from the issue worktree.
7. For a known non-OMP runtime, `herdr-tui` and `herdr-desktop` retain the managed Pi bootstrap. `outside` and `tern` continue inline through the existing worktree gate and selected spec-backed or no-spec handoff; Tern does not invoke the unsupported host `agent-start` operation.
8. OMP goal completion continues through the existing validation, local commit, and `in-review` requirements.

If current-agent identity cannot be read, its runtime configuration is malformed, or a built-in runtime type is missing from or cannot be verified against Kanpal's registry, the workflow must not infer OMP from the host or executable and must stop before assignment, status mutation, or selecting an implementation agent. If the OMP executable is unavailable or the launch fails, it reports the failure and does not claim implementation started or apply another status transition. Since the existing status transition occurs before launch, the issue remains `in-progress`; the workflow does not attempt a rollback.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | OMP uses goal mode, not Pi `/goal` | Start Runtime Branch | Authenticated runtime configuration, OMP CLI | 3, 6 |
| 1.2 | Other supported runtimes retain current behavior | Start Runtime Branch | Kanpal runtime registry and existing Kiro, `/goal`, and host paths | 3, 7 |
| 1.3 | Unreliable identity does not select OMP | Start Runtime Branch | `kanpal_get_me`, `kanpal_list_agent_runtimes` | 2–4 |
| 1.4 | Launch failures are reported | OMP Goal Builder and Launch | Configured OMP command result | 6 |
| 1.5 | Pi under Tern continues inline through the issue worktree | Start Runtime Branch | Authenticated runtime and host adapter worktree lookup | 7 |
| 2.1 | Goal includes key, mode, and implementation scope | OMP Goal Builder | Issue details and approved spec/task paths | 6 |
| 2.2 | Goal preserves isolated worktree constraint | Worktree Gate and OMP Goal Builder | Existing worktree path and branch gate | 1, 6 |
| 2.3 | Missing mode/scope stops incomplete launch | OMP Goal Builder | Start mode and approved scope | 6 |
| 3.1 | OMP branch is covered and excludes Pi `/goal` | Issue Skill Contract Tests | Workflow text assertions | 3, 6 |
| 3.2 | Non-OMP behavior is covered | Issue Skill Contract Tests | Workflow text assertions | 7 |
| 3.3 | Goal context and worktree constraint are covered | Issue Skill Contract Tests | Workflow text assertions | 6 |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Start Runtime Branch | Workflow | Selects OMP versus existing handoff before host bootstrap | 1.1–1.3, 1.5 | Current agent, runtime registry, and host adapter (P0) | State |
| OMP Goal Builder and Launch | Workflow/CLI | Builds and launches the complete issue-specific goal | 1.4, 2.1–2.3 | Issue data and worktree gate (P0), OMP CLI (P0) | Service |
| Issue Skill Contract Tests | Validation | Protects OMP and existing runtime behavior | 1.5, 3.1–3.3 | Start workflow (P1) | — |

### Start Runtime Branch
- Always reads the authenticated agent once after issue/worktree lookup and before assignment, status transition, or host agent startup; reuse its agent ID for self-assignment when needed.
- Selects OMP only for `runtime.type == "custom"` and exact `runtime.name == "OMP"`.
- Recognizes built-in types from `kanpal_list_agent_runtimes` and requires non-OMP custom identities to have a configured name and command.
- Does not use host-runtime values or `command -v omp` as identity.
- For a verified Pi runtime under Tern, keeps the current session, uses Tern's worktree lookup and the existing worktree gate, and never invokes Tern's unsupported `agent-start` operation.

### OMP Goal Builder and Launch
- Uses existing issue details and selected mode rather than reconstructing missing issue scope.
- Spec-backed goals name the approved specification and ordered tasks; no-spec goals include the issue description and acceptance criteria.
- Includes issue key, exact worktree requirement, and explicit implementation/verification expectations.
- Directs implementation to use TDD: demonstrate a failing relevant test, make the smallest change, and rerun relevant checks.
- Requires validation procedures from selected task-specific skills, command/result evidence in the completion report, and honest failure reporting; unrun checks are not reported as passed.
- Runs the configured OMP runtime command with `--auto-approve --goal "<precise goal>"` and the current directory set to the verified issue worktree.
- Reports missing goal inputs or process failure without claiming a successful launch.

### Issue Skill Contract Tests
- Extends the existing `test_issue_skills.py` start-workflow checks.
- Covers exact OMP runtime selection and command, goal context, no Pi `/goal` on OMP, identity uncertainty, missing-scope refusal, and preserved non-OMP spec/direct/managed launch paths.

## Error Handling

- If `kanpal_get_me` fails, a custom runtime is missing its name or command, or a built-in type is absent from or cannot be verified against `kanpal_list_agent_runtimes`, stop before assignment, status mutation, or selecting an implementation handoff; do not fall back to a potentially incompatible `/goal` command.
- If the OMP goal cannot be built from the issue and selected mode, stop before launching and report the missing scope.
- If `omp` is unavailable or returns a launch failure, report the command failure without claiming implementation started or applying another status transition. The issue remains `in-progress`, matching the existing status transition that occurs before handoff; do not attempt a rollback.
- Existing failures in issue, assignment, host, or worktree gates retain their current handling.

## Testing Strategy

### Contract Tests
- Verify the authenticated custom runtime with exact name `OMP` selects `--auto-approve --goal`, skips managed-host Pi startup, and does not use the Pi `/goal` command.
- Verify built-in runtime identities against Kanpal's runtime registry and stop when the identity is missing, malformed, or unregistered.
- Verify the goal contract includes issue key, selected spec/no-spec context, implementation scope, isolated worktree requirement, TDD, required skill validation, and command/result evidence reporting.
- Verify non-OMP spec-backed, direct `/goal`, and managed-host launch instructions remain present.
- Verify Pi under Tern continues in the current session through the existing worktree gate and selected spec-backed or no-spec handoff without invoking host `agent-start`.
- Verify identity uncertainty and missing goal scope stop before launch; do not select OMP by host identity or executable availability.
- Verify an unavailable OMP executable or failed launch is reported without a success claim, while the issue remains `in-progress` under the existing pre-launch status transition.

### Technical Integration Smoke Checks
- From an OMP session outside the issue worktree, confirm `kanpal_get_me` reports a custom runtime named `OMP`, managed-host Pi startup is skipped, and the configured command starts from the ASK issue worktree.
- In a Pi session outside the issue worktree, confirm the authenticated `pi` runtime and Tern host, resolve the exact issue worktree, and confirm the current Pi session continues through the selected spec-backed or no-spec handoff without a separate agent launch.
- These are technical integration checks of runtime and worktree contracts, not user acceptance testing.

