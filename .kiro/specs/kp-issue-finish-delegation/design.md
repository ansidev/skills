# Technical Design

## Overview

This change makes the existing `kp-issue finish` Rebase step handle nested-skill delegation according to the active session's actual capabilities. If the `wt-rebase` instructions are loaded and can be followed through an available supported path, the agent follows them even when there is no distinct skill-call tool. The agent reports a blocker only after checking the supported paths.

The feature changes a Markdown workflow contract and its Python contract checks. It adds no runtime component, dependency, data model, or host integration.

### Goals
- Prevent false stops caused solely by absence of a separate skill-call tool.
- Preserve the loaded `wt-rebase` procedure and finish safety constraints.
- Make genuine blocker reports specific and continue independent authorized steps where permitted.

### Non-Goals
- Change `wt-rebase` commands or conflict-resolution behavior.
- Add a new skill invocation API, host adapter operation, or agent integration.
- Change finish issue-status, merge, or cleanup rules.

## Boundary Commitments

### This Spec Owns
- The delegation and blocker-resolution instructions in the finish workflow's Rebase step.
- Contract checks for the false-stop and genuine-blocker cases.

### Out of Boundary
- `wt-rebase` procedure semantics and Git rebase safety.
- General invocation conventions already covered by `kp-issue-agent-portability`.
- Host-runtime, Kanpal, merge, and cleanup behavior.

### Allowed Dependencies
- Existing `wt-rebase` skill instructions and the active agent's supported skill-loading/execution path.
- Existing `kp-issue finish` status and safety rules.
- Python `unittest` contract checks in `tests/test_issue_skills.py`.

### Revalidation Triggers
- A change to the finish Rebase step or its invocation contract.
- A change to how supported agent skill mechanisms work.
- A change to `wt-rebase` safety requirements that affects delegated execution.

## Architecture

### Existing Architecture Analysis
The repository implements issue workflows as self-contained Markdown instructions and protects their contracts with Python tests. The finish workflow already owns the Rebase step and defines the failure behavior. No executable runtime or architectural layer is needed for this feature.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Extend the existing workflow contract and its test coverage.
- **Domain boundary**: `finish.md` owns when and how rebase delegation proceeds; `wt-rebase` remains authoritative for the rebase procedure itself.
- **Existing patterns preserved**: Explicit stop conditions, fresh evidence, no direct bypass of required workflow steps, and issue status unchanged on failure.
- **Steering compliance**: Keep the change in the owning skill package and use the existing contract-test module; add no dependency or parallel automation path.

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/finish.md` — clarify capability checking, inline following of already-loaded `wt-rebase` instructions, and genuine blocker reporting in the Rebase step.
- `tests/test_issue_skills.py` — add assertions for executable loaded instructions, checked invocation paths, precise blockers, and preserved safety invariants.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Check supported skill paths | Finish Rebase instructions | Agent skill mechanism | Rebase delegation |
| 1.2 | Follow executable loaded instructions | Finish Rebase instructions | Loaded `wt-rebase` procedure | Rebase delegation |
| 1.3 | Do not infer operation failure from absent tool | Finish Rebase instructions | Agent capability check | Rebase delegation |
| 1.4 | Preserve rebase safety | Finish Rebase instructions | `wt-rebase` procedure | Rebase failure |
| 2.1 | Name confirmed unavailable capability | Finish Rebase instructions | Blocker report | Rebase failure |
| 2.2 | Preserve issue status and report worktree state | Finish Rebase instructions | Existing finish safety contract | Rebase failure |
| 2.3 | Continue permitted independent steps | Finish workflow instructions | Existing finish safety contract | Closeout continuation |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Finish Rebase delegation contract | Workflow instructions | Resolve nested-skill execution and genuine failure behavior | 1.1–1.4, 2.1–2.3 | `wt-rebase` procedure (P0), finish safety rules (P0) | Instruction contract |
| Finish workflow contract checks | Tests | Guard delegation and blocker behavior | 1.1–1.4, 2.1–2.3 | Finish Rebase delegation contract (P0) | Python unittest assertions |

### Workflow Instructions

- The named `wt-rebase` workflow remains required.
- The agent first uses the session's supported skill mechanism when available.
- If no distinct invocation tool is available, but `wt-rebase` instructions are already loaded and executable, the agent follows those instructions using available tools while preserving all procedure constraints.
- The agent does not execute a skill name as a shell command and does not improvise a substitute rebase procedure.
- If no supported path can execute the loaded procedure, the agent states which capability it checked and found unavailable. It does not describe an untried path as unavailable.
- A genuine rebase failure retains the current issue status and requires the existing worktree status report. Other safe, authorized finish steps continue only where existing workflow rules permit.

### Contract Checks

The existing test module will assert both sides of the decision: loaded instructions are followed when executable despite missing distinct invocation tooling, and actual unavailability produces a specific blocker while preserving existing status and safety rules. Existing invocation-form coverage remains intact.

## Testing Strategy

- Contract test: the Rebase instructions explicitly distinguish the absent-tool case from a genuinely unavailable execution path.
- Contract test: loaded, executable `wt-rebase` instructions remain actionable without a separate skill-call tool.
- Contract test: genuine rebase failure preserves issue status and requires worktree-state evidence.
- Contract test: existing supported invocation forms and shell-command prohibition remain present.
