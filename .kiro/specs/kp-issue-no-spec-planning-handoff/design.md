# Technical Design: kp-issue-no-spec-planning-handoff

## Overview
This change extends the existing no-spec Path B handoff in `kp-issue plan`. After the workflow verifies the issue is in `todo` and reports the no-spec result, it asks whether to run the supported `/kp-issue start <issue-key> --no-spec` command. Only an explicit Yes starts implementation.

### Goals
- Preserve explicit Path B recognition and the no-spec rationale in the planning report.
- Offer a structured start decision only after verified `todo` status.
- Invoke the supported no-spec start workflow only after explicit Yes.
- Preserve spec-backed approvals and their existing start question.
- Keep relevant workflow copies and contract assertions aligned.

### Non-Goals
- Change `kp-issue start` argument parsing or implementation.
- Start implementation without an explicit affirmative answer.
- Change discovery classification or the default approved-spec route.
- Generate synthetic spec files for Path B.

## Boundary Commitments

### This Spec Owns
- Path B classification handling and the no-spec planning report.
- The structured start decision after verified `todo` status.
- The Yes invocation behavior and no-start behavior for all other responses.
- Regression assertions for Path B, failure safety, and the spec-backed route.
- Synchronization of repository-owned workflow visualizations that describe these routes.

### Out of Boundary
- The implementation and argument contract of `kp-issue start`; ASK-61 owns its `--no-spec` mode.
- Discovery's path selection and Kanpal workflow definitions.
- Changes to spec-backed approval requirements or its existing start prompt.

### Allowed Dependencies
- `kiro-discovery`'s explicit Path B/no-spec-needed result.
- ASK-61's `/kp-issue start <issue-key> --no-spec` contract.
- Existing Kanpal issue read, assignment, and status operations.
- Existing `kp-issue plan` worktree validation and host-runtime adapter.
- Repository workflow assertions and configured installed skill copies.

### Revalidation Triggers
- A change to the explicit Path B result or its discovery rationale contract.
- A change to ASK-61's `--no-spec` command syntax or behavior.
- A change to assignment/status contracts or spec-backed approval gates.
- A change to how workflow copies are installed or validated.

## Architecture

### Existing Architecture Analysis
`kp-issue plan` is a documentation-defined workflow. It validates issue and worktree state, runs discovery to choose a path, applies approvals to spec-backed paths, and updates Kanpal status. Before this spec, Path B verified and reported the direct no-spec handoff but terminated without asking whether to start. This spec adds the explicit start choice and aligns repository-owned workflow documentation. ASK-61 supplies the downstream no-spec start behavior. Repository tests assert workflow text contracts and copy consistency.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Extend the existing Path B branch; no new runtime component or dependency.
- **Domain boundary**: Plan owns discovery classification, status handoff, user decision, and reporting. Start owns implementation and interpretation of `--no-spec`. Repository-owned workflow visualizations summarize Plan's routes and must stay aligned without changing runtime ownership.
- **Existing patterns preserved**: Worktree validation, issue revalidation, assignment preservation, stop-on-error behavior, spec approvals, and the spec-backed start question.
- **Dependency direction**: `kp-issue plan` may invoke the existing `kp-issue start --no-spec` workflow after explicit Yes. The start workflow does not depend on the planner.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Workflow | Markdown skill instructions | Define Path B decision and handoff | Existing repository pattern |
| Issue state | Kanpal MCP | Read, assign, and verify status | Existing operations |
| Host/runtime | Vendored host-runtime adapter | Validate and launch worktree agents | No adapter changes |
| Validation | Python `unittest` | Assert workflow behavior and copy consistency | Existing contract tests |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/plan.md` — add the post-verification Yes/No decision for Path B and preserve all other branch rules.
- `tests/test_issue_skills.py` — cover the Path B prompt, affirmative invocation, negative and invalid outcomes, status gating, spec-backed behavior, and repository-owned workflow mirror parity.
- `docs/skills/kp-issue/workflow.md` — update the existing Mermaid overview to show the verified-todo Path B choice and explicit-Yes-only start invocation.

Changes stay within repository-maintained skill, workflow documentation, and test files. Global or user-installed skill directories are managed separately by `config.yaml` and are not implementation targets for this spec.

## System Flows

```mermaid
flowchart TD
    Discovery --> ExplicitPathB
    Discovery --> SpecPath
    Discovery --> UnknownResult
    ExplicitPathB --> PreserveAssignment
    PreserveAssignment --> VerifyTodo
    VerifyTodo --> ReportAndAsk
    ReportAndAsk --> ExplicitYes
    ReportAndAsk --> OtherAnswer
    ExplicitYes --> InvokeNoSpecStart
    OtherAnswer --> LeaveForLater
    SpecPath --> GenerateAndApproveSpec
    GenerateAndApproveSpec --> VerifySpecAndTodo
    VerifySpecAndTodo --> AskSpecBackedStart
    UnknownResult --> StopWithoutStatusChange
```

The Path B prompt is available only after `todo` is verified. Only an explicit Yes invokes the supported no-spec start command. A decline, cancellation, missing answer, or unrecognized response leaves implementation for later.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Recognize explicit Path B | Plan Workflow | Discovery result | Path B branch |
| 1.2 | Preserve applicable behavior for other discovery paths | Plan Workflow | Discovery result | Spec branch |
| 1.3 | Fail closed on missing, failed, or ambiguous discovery | Plan Workflow | Discovery result; Kanpal state | Unknown branch |
| 1.4 | Report no-spec outcome and rationale | Plan Workflow | Planning report | Path B branch |
| 2.1 | Preserve or establish assignment before transition | Plan Workflow | Kanpal assignment | Direct handoff branch |
| 2.2 | Verify `todo` before the decision | Plan Workflow | Kanpal issue state | Direct handoff branch |
| 2.3 | Ask whether to run the supported no-spec command | Plan Workflow | Structured user decision; ASK-61 command | Direct handoff branch |
| 2.4 | Invoke only after explicit Yes | Plan Workflow | Structured user decision; `kp-issue start --no-spec` | Yes branch |
| 2.5 | Do not invoke for any non-Yes response | Plan Workflow; Workflow Assertions | Structured user decision | Other-answer branch |
| 2.6 | Report status failures truthfully and do not ask to start | Plan Workflow; Workflow Assertions | Kanpal issue state | Failure branch |
| 3.1 | Preserve requirements, design, and tasks approval gates | Plan Workflow; Workflow Assertions | Spec metadata | Spec-backed branch |
| 3.2 | Preserve the existing spec-backed start question | Plan Workflow; Workflow Assertions | Structured user decision | Spec-backed branch |
| 3.3 | Assert both handoff routes and copies | Workflow Assertions | Canonical and installed workflows | Both branches |
| 4.1 | Keep inventory rows and headings aligned | Workflow Assertions | `skills/` inventory | Inventory parity checks |
| 4.2 | Keep counts and configured state aligned | Workflow Assertions | `skills/` inventory; `config.yaml` | Inventory parity checks |

## Components and Interfaces

| Component | Domain/Layer | Intent | Requirements | Key Dependencies | Contracts |
|-----------|--------------|--------|--------------|------------------|-----------|
| Plan Workflow | Issue planning | Route outcomes and gate the Path B start decision | 1, 2, 3 | Discovery; Kanpal; ASK-61 command | State |
| Workflow Assertions | Regression checks | Cover routing, handoff outcomes, workflow visualization parity, and inventory parity | 3, 4 | Canonical workflow and repository inventory | State |

### Plan Workflow
- **Inbound**: Discovery result and verified issue/worktree state.
- **Outbound**: Kanpal assignment/status operations; structured user decision; optional `kp-issue start <issue-key> --no-spec` invocation.
- **Path B postconditions**: The report states no spec was created, includes the Path B rationale, and is issued only after `todo` verification. The prompt asks whether to start with `--no-spec`. Only explicit Yes invokes the command.
- **Other responses**: No, Other, cancellation, no answer, tool failure, or unrecognized response do not invoke start; implementation remains available for later.
- **Spec path postconditions**: Required files and approvals are verified before transition; the existing `/kp-issue start <issue-key>` question remains.
- **Failure contract**: Missing, failed, ambiguous, unapproved, or unverifiable results stop with actual status and no completion claim. A status failure prevents presenting the Path B start question.
- **State**: No new persisted state.

### Workflow Assertions
- Assert the Path B prompt names the supported command and explicit Yes is the only invocation path.
- Assert negative, cancelled, unanswered, failed, and unrecognized outcomes do not invoke start.
- Assert missing, failed, or ambiguous discovery cannot select Path B or advance status.
- Assert spec-backed approval and start-question behavior remains intact.
- Synchronize the repository-owned Mermaid overview with the canonical Path B and spec-backed routes; assert mirror parity and keep dependency inventory assertions aligned with repository sources.

## Error Handling

| Failure | Required response |
|---------|-------------------|
| Discovery result absent, failed, or ambiguous | Stop; leave status unchanged; report unresolved discovery. |
| ASK-61 `--no-spec` dependency absent from the implementation baseline | Stop; do not advertise or invoke an unsupported command. |
| Assignment or status update fails | Stop; report the Kanpal error and current status. |
| Final `todo` status cannot be verified | Do not ask to start or claim the handoff completed. |
| User decision tool fails or returns no recognized Yes | Do not invoke start; leave implementation available for later. |
| Spec files or approvals fail on a spec-backed path | Preserve stop-before-transition behavior. |

## Testing Strategy
- Assert explicit Path B reports no spec and rationale, then asks about `/kp-issue start <issue-key> --no-spec` only after `todo` verification.
- Assert only explicit Yes invokes the no-spec start command.
- Assert No, Other, cancellation, missing answer, tool failure, and unrecognized answers do not invoke start.
- Assert absent, failed, or ambiguous discovery cannot select Path B or advance status.
- Assert spec-backed paths retain requirements/design/tasks approval checks and the existing start question.
- Verify the repository-owned Mermaid workflow overview matches the canonical Path B Yes/No/Other choice and spec-backed route; do not modify global installed skill directories.
- Verify dependency inventory rows, headings, counts, and configuration notes match `skills/` and `config.yaml`.
