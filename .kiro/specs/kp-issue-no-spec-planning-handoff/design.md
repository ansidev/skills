# Technical Design: kp-issue-no-spec-planning-handoff

## Overview
This change completes planning when discovery explicitly returns Path B and says a specification is not needed. The plan workflow records the discovery rationale, verifies a direct handoff in `todo`, and reports `/kp-issue start <issue-key> --no-spec` as the supported next command without invoking it. ASK-61 owns the optional start mode; the default start path and its approved-spec gate remain unchanged.

### Goals
- Recognize only an explicit Path B/no-spec-needed result.
- Complete and report a verified direct implementation handoff with the ASK-61 command.
- Preserve assignment and stop safely on missing or ambiguous discovery, status failures, or unverifiable state.
- Preserve spec-backed approval gates and their existing start question.
- Keep workflow copies and assertions aligned, including local skill inventory parity.

### Non-Goals
- Change `kp-issue start` argument parsing or implementation behavior.
- Invoke `kp-issue start` automatically from planning.
- Change discovery classification or the default approved-spec start path.
- Generate synthetic spec files for Path B.

## Boundary Commitments

### This Spec Owns
- Path B classification handling and the no-spec planning report.
- Assignment preservation, `todo` status verification, and the direct handoff command text.
- Regression assertions for Path B, uncertain discovery, and the spec-backed route.
- Synchronization of the planning workflow copies and the scoped dependency inventory parity correction.

### Out of Boundary
- The implementation and argument contract of `kp-issue start`; ASK-61 owns its `--no-spec` mode.
- Invocation of implementation from `kp-issue plan`.
- Discovery's path selection and the spec-backed approval process.
- Kanpal workflow definitions or host-runtime behavior.

### Allowed Dependencies
- `kiro-discovery`'s explicit Path B/no-spec-needed result.
- ASK-61's completed `/kp-issue start <issue-key> --no-spec` contract. This mode must be present in the implementation baseline; this spec does not duplicate its implementation.
- Existing Kanpal issue read, assignment, and status operations.
- Existing `kp-issue plan` worktree validation and host-runtime adapter.
- `tests/test_issue_skills.py`, local skill directories, and `config.yaml` as sources for workflow and inventory assertions.

### Revalidation Triggers
- A change to discovery path names or the explicit Path B/no-spec-needed result.
- A change to ASK-61's `--no-spec` command syntax or behavior.
- A change to assignment/status contracts or the spec-backed approval/start gates.
- A change to skill installation/copy conventions or the local skill inventory.

## Architecture

### Existing Architecture Analysis
`kp-issue plan` is a documentation-defined workflow. It validates issue and worktree state, calls discovery to choose a planning path, applies approvals to spec-backed paths, and updates Kanpal status. ASK-61 extends `kp-issue start` with an explicit `--no-spec` mode while preserving its default approved-spec behavior. The repository tests assert workflow text contracts and inventory parity.

### Architecture Pattern & Boundary Map
- **Selected pattern**: A distinct Path B branch in the existing plan workflow; no new runtime component or dependency.
- **Domain boundary**: Plan owns discovery classification, status handoff, and reporting. Start owns execution and interpretation of `--no-spec`.
- **Existing patterns preserved**: Worktree validation, issue revalidation, assignment preservation, stop-on-error behavior, spec approvals, and the spec-backed start question.
- **Integration prerequisite**: The implementation baseline must contain ASK-61's `--no-spec` support. If absent, the implementation must first make that completed dependency available; it must not silently claim the command is supported or reimplement start behavior within ASK-54.

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/plan.md` — define explicit Path B handling, failure behavior, verified `todo` reporting, and the no-spec start command; preserve the spec-backed route.
- `tests/test_issue_skills.py` — assert the no-spec command handoff, fail-closed discovery, spec-backed gates, and inventory parity.
- `docs/skill-dependencies.md` — keep the skill inventory and configured-state documentation aligned with local directories and `config.yaml`.
- Installed `.agents/skills/kp-issue/commands/plan.md` — synchronize with the repository workflow; the Pi-visible path remains the existing installed copy.

## System Flows

```mermaid
flowchart TD
    Discovery --> ExplicitPathB
    Discovery --> SpecPath
    Discovery --> UnknownResult
    ExplicitPathB --> PreserveAssignment
    PreserveAssignment --> VerifyTodo
    VerifyTodo --> ReportNoSpecCommand
    SpecPath --> GenerateAndApproveSpec
    GenerateAndApproveSpec --> VerifySpecAndTodo
    VerifySpecAndTodo --> AskSpecBackedStart
    UnknownResult --> StopWithoutStatusChange
```

The Path B terminal report names `/kp-issue start <issue-key> --no-spec` and does not invoke it. The spec-backed route retains its existing explicit start question.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1–1.4 | Recognize explicit Path B, preserve other routes, fail closed, and report rationale | Plan Workflow | Discovery result | Path B / spec / unknown branches |
| 2.1–2.4 | Preserve assignment, verify `todo`, report the no-spec command, and report failures truthfully | Plan Workflow | Kanpal issue operations; ASK-61 command contract | Direct handoff branch |
| 3.1–3.3 | Preserve spec approvals and start question; assert both routes | Plan Workflow; Workflow Assertions | Spec metadata; user decision | Spec-backed branch |
| 4.1–4.2 | Match inventory rows, headings, counts, and configured-state notes to repository sources | Workflow Assertions | `skills/` inventory; `config.yaml` | Inventory parity checks |

## Components and Interfaces

| Component | Domain/Layer | Intent | Requirements | Key Dependencies | Contracts |
|-----------|--------------|--------|--------------|-----------------|-----------|
| Plan Workflow | Issue planning | Route explicit Path B and spec-backed outcomes to distinct valid handoffs | 1, 2, 3 | Discovery result; Kanpal state; ASK-61 command contract | Workflow state |
| Workflow Assertions | Regression checks | Cover outcome routing, failure safety, copy consistency, and inventory parity | 3, 4 | Canonical workflow and repository inventory | Test assertions |

### Plan Workflow
- **Inbound**: Discovery result and verified issue/worktree state.
- **Outbound**: Kanpal assignment/status operations and a final planning report.
- **Path B postconditions**: The report includes the explicit Path B rationale, says no spec was created, confirms the issue is `todo`, and identifies `/kp-issue start <issue-key> --no-spec`; planning does not invoke start.
- **Spec path postconditions**: Required files and approvals are verified before transition; the existing `/kp-issue start <issue-key>` question remains.
- **Failure contract**: Missing, failed, ambiguous, unapproved, or unverifiable results stop with actual status and no completion claim.
- **State**: No new persisted state.

### Workflow Assertions
- Assert the Path B direct handoff includes the ASK-61 command and excludes automatic invocation.
- Assert missing, failed, and ambiguous discovery cannot select Path B or advance status.
- Assert spec-backed approval and start-question behavior remains intact.
- Assert workflow copies and dependency inventory documentation match repository sources.

## Error Handling

| Failure | Required response |
|---------|-------------------|
| Discovery result absent, failed, or ambiguous | Stop; leave status unchanged; report unresolved discovery. |
| ASK-61 `--no-spec` dependency is absent from the implementation baseline | Stop integration and report the missing dependency; do not claim the handoff command is available. |
| Assignment or status update fails | Stop; report the Kanpal error and current status. |
| Final `todo` status cannot be verified | Do not claim handoff completion or start implementation. |
| Spec files or approvals fail on a spec-backed path | Preserve stop-before-transition behavior. |

## Testing Strategy
- Assert explicit Path B reports no spec, its rationale, verified direct handoff, and `/kp-issue start <issue-key> --no-spec`, without invoking start.
- Assert absent, failed, or ambiguous discovery cannot select Path B or advance status.
- Assert spec-backed paths retain requirements/design/tasks approval checks and the `/kp-issue start <issue-key>` decision.
- Verify installed workflow copies match the canonical file.
- Verify dependency inventory rows, headings, counts, and configuration notes match `skills/` and `config.yaml`.
