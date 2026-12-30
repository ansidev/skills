# Technical Design: kp-issue-no-spec-planning-handoff

## Overview
This change gives `kp-issue plan` a complete, explicit handoff when `kiro-discovery` reports Path B and says a specification is not needed. It serves agents planning simple issues and users who need to know whether the issue is ready for direct implementation.

The workflow records the no-spec result and its rationale in the planning report, verifies a direct implementation handoff in `todo`, and ends without offering `kp-issue start`. Spec-backed issues continue through all three approvals and retain the existing start decision.

### Goals
- Complete planning for an explicit no-spec-needed outcome with an actionable, clearly reported handoff.
- Keep missing, failed, or ambiguous discovery results from being treated as Path B.
- Preserve spec-backed approval and start behavior.
- Keep the repository workflow, installed workflow copy, and regression assertions aligned.
- Keep the dependency inventory document and its count assertions aligned with the 14 current local skill directories and configured states.

### Non-Goals
- Make `kp-issue start` work without an approved specification.
- Change `kiro-discovery` path selection.
- Generate synthetic spec files for Path B.
- Change host runtime, assignment, or Kanpal contracts.

## Boundary Commitments

### This Spec Owns
- The Path B outcome branch and its terminal planning report.
- The distinction between the Path B direct handoff and the existing spec-backed route.
- Regression assertions for these workflow outcomes and synchronized workflow copies.
- The local skill dependency inventory and its count/configuration parity assertions, including an accurate account of unconfigured skill directories.

### Out of Boundary
- The behavior of `kp-issue start` and implementation execution.
- Discovery classification and the requirements/design/tasks approval process for spec-backed issues.
- Kanpal workflow definitions or host runtime behavior.

### Allowed Dependencies
- `kiro-discovery`'s explicit Path B/no-spec-needed result.
- Existing Kanpal issue read, assignment, and status operations.
- Existing `kp-issue plan` worktree validation and safety rules.
- Repository assertions in `tests/test_issue_skills.py`.
- Local skill directories and install state in `config.yaml` as the sources for dependency inventory documentation.

### Revalidation Triggers
- A change to the discovery path names or the wording/shape used to identify Path B.
- A change to the status or assignment contract for issue planning.
- A change to the approved-spec prerequisite or final prompt in `kp-issue start` / `kp-issue plan`.
- A change to how repository skills are installed or copied.
- A change to the local skill inventory or its configured install states.

## Architecture

### Existing Architecture Analysis
`kp-issue plan` is a documentation-defined workflow. It validates issue and worktree state, uses discovery to choose a planning path, applies approval gates to spec generation, verifies files and metadata, and updates Kanpal status. `kp-issue start` is a separate workflow that locates and validates the approved spec before implementation. The repository tests assert the workflow text contract; they do not execute the natural-language workflow itself.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Explicit branch in the existing planning workflow; no new runtime component or dependency.
- **Domain boundary**: The plan workflow owns Path B classification handling and reporting. The start workflow continues to own only approved-spec implementation handoff.
- **Existing patterns preserved**: Linked worktree validation, issue revalidation, assignment preservation, stop-on-error behavior, spec approval gates, and final start question for spec-backed work.
- **New components**: No runtime components. Existing regression checks also cover dependency inventory parity; the inventory document is corrected as the artifact those checks validate.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Workflow | Markdown skill instructions | Define Path B and spec-backed control flow | Existing repository convention |
| Regression checks | Python `unittest` | Assert distinct handoff and approval contracts | Existing test module |
| Issue state | Existing Kanpal MCP operations | Assignment and `todo` status verification | No contract changes |
| Runtime | Existing host-runtime adapter | Worktree and caller-context operations | No changes required |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/plan.md` — define explicit Path B handling, stop behavior for uncertain outcomes, todo verification, and the no-start terminal report; retain the spec-backed branch.
- `tests/test_issue_skills.py` — assert the Path B handoff, spec-backed gates, and current local skill inventory/counts.
- `docs/skill-dependencies.md` — synchronize matrix rows, reference headings, counts, and configured-state notes with local skill directories and `config.yaml`.
- Installed `kp-issue/commands/plan.md` under `$HOME/.agents/skills/` — synchronize the deployed workflow with the repository source; `$HOME/.pi/agent/skills/kp-issue` resolves to this installed copy.

## System Flows

```mermaid
flowchart TD
    Discovery --> ExplicitPathB
    Discovery --> SpecPath
    Discovery --> UnknownResult
    ExplicitPathB --> RecordDirectHandoff
    RecordDirectHandoff --> VerifyTodo
    VerifyTodo --> ReportDirectImplementation
    SpecPath --> GenerateAndApproveSpec
    GenerateAndApproveSpec --> VerifySpecAndTodo
    VerifySpecAndTodo --> AskStartDecision
    UnknownResult --> StopWithoutStatusChange
```

The Path B branch starts only when discovery explicitly identifies Path B and no spec needed. It ends after the direct handoff report and does not enter spec verification or the start decision. The spec path retains its existing gates.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1, 1.2, 1.3, 1.4 | Recognize explicit Path B, preserve other paths, fail closed, and report rationale | Plan Workflow | Discovery result contract | Path B / spec / unknown branches |
| 2.1, 2.2, 2.3, 2.4 | Assign, hand off in verified todo, skip start prompt, and report failures truthfully | Plan Workflow | Kanpal issue read/assign/status | Direct handoff branch |
| 3.1, 3.2, 3.3 | Preserve spec approvals and start decision, and test both routes | Plan Workflow; Workflow Assertions | Spec metadata; user decision gate | Spec-backed branch and regression checks |
| 4.1, 4.2 | Match skill inventory rows, headings, counts, and configured-state notes to repository sources | Workflow Assertions | `skills/` inventory; `config.yaml` | Inventory parity checks |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Plan Workflow | Issue planning | Route explicit no-spec and spec-backed outcomes to separate valid handoffs | 1, 2, 3 | Discovery result (P0); Kanpal state (P0) | Workflow state |
| Workflow Assertions | Regression checks | Cover both workflow branch contracts and inventory documentation parity | 3, 4 | Canonical workflow and repository inventory (P0) | Test assertions |

### Plan Workflow
- **Requirements**: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2
- **Inbound**: `kiro-discovery` outcome (P0); verified issue and worktree state (P0).
- **Outbound**: Kanpal issue assignment and status update; final planning report.
- **Preconditions**: Issue remains in backlog after required worktree and issue revalidation.
- **Path B postconditions**: Discovery result and reason are included in the report; assignment is preserved or established; final status is fetched and confirmed as `todo`; report labels the result as direct implementation and does not offer `/kp-issue start`.
- **Spec path postconditions**: Existing files and approvals are verified before transition; the existing `/kp-issue start` question is retained.
- **Failure contract**: Missing, failed, ambiguous, unapproved, or unverifiable results stop with the actual issue status and no completion claim.
- **State**: No new persisted state is introduced.

### Workflow Assertions
- **Requirements**: 3.3, 4.1, 4.2
- **Intent**: Assert that explicit Path B completes as a direct handoff, uncertain discovery does not advance status, spec-backed planning still enforces approvals and the start question, and dependency inventory counts match current repository sources.
- **Boundary**: The test module verifies text contracts and repository inventory parity. Installed workflow synchronization is checked against the repository source without making the portable unit tests depend on a developer home directory.


## Error Handling

| Failure | Required response |
|---------|-------------------|
| Discovery result absent, failed, or ambiguous | Stop; leave issue status unchanged; report the result as unresolved. |
| Assignment or status update fails | Stop; report the Kanpal error and existing status. |
| Final `todo` status cannot be verified | Do not claim handoff completion and do not offer `kp-issue start`. |
| Spec files or approvals fail verification on spec path | Preserve the current stop-before-transition behavior. |

## Testing Strategy
- **Workflow contract assertions**: Explicit Path B is handled without requiring a brief/spec or approvals; the terminal result names the direct implementation handoff and excludes the start prompt.
- **Failure assertions**: Absent, failed, or ambiguous discovery cannot select Path B or advance status.
- **Compatibility assertions**: Spec-required paths retain requirements/design/tasks approval checks, final `todo` verification, and the start question.
- **Copy synchronization**: Copy the canonical workflow to the one installed `.agents` path and compare the repository, `.agents`, and Pi-visible paths byte-for-byte; do not run a repo-wide skill apply for this task.
- **Inventory parity**: Verify matrix rows and reference headings match the sorted local skill directories and that count/configuration statements match `config.yaml`; update the document as needed to make the existing assertions accurate.
