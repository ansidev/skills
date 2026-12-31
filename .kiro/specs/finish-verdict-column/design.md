# Technical Design: finish-verdict-column

## Overview
This change implements an explicit PASS/FAIL judgment in the behavior-defining instructions for the `kp-issue finish` workflow and its contract tests. Operators can scan checklist outcomes while retaining the existing Result and Evidence details. The skill instructions are the workflow implementation surface; this work does not add ancillary user documentation.

### Goals
- Put `Verdict` directly after `Result` in the stable report table.
- Define and apply the exact two-value mapping across all checklist rows.
- Preserve the existing closeout workflow and its other report columns.

### Non-Goals
- Change checklist items, closeout actions, evidence collection, knowledge handling, status transitions, or report persistence.
- Add code components, libraries, or runtime behavior.

## Boundary Commitments

### This Spec Owns
- The per-checklist-row Verdict meaning and allowed values.
- The stable closeout report header and row format.
- Contract coverage for the workflow instructions and report format.

### Out of Boundary
- The meaning or collection of existing Result and Evidence values.
- Any closeout operation or auto-approval behavior.
- Creation or persistence of a report file.

### Allowed Dependencies
- Existing closeout checklist outcomes and evidence in `skills/kp-issue/commands/finish.md`.
- Existing finish workflow contract tests in `tests/test_issue_skills.py`.

### Revalidation Triggers
- Reordering or renaming the report columns.
- Changing what counts as a successfully completed checklist item.
- Changing Result values or checklist structure in a way that affects verdict assignment.

## Architecture

### Existing Architecture Analysis
The feature changes the behavior-defining instruction contract in the canonical `kp-issue finish` skill file; this file is the implementation surface consumed to run the agent workflow, rather than ancillary documentation. The existing test suite validates that behavior through contract assertions. There is no separate runtime component or new dependency.

### Architecture Pattern & Boundary Map
- Selected pattern: Implement the verdict behavior in the existing canonical finish skill and protect it with contract tests.
- Domain boundary: `finish.md` owns the behavior-defining instructions and output template; `test_issue_skills.py` verifies the contract.
- Existing patterns preserved: Markdown table output, existing Result and Evidence values, and terminal-only report behavior.
- New components: None.

### Technology Stack
| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Documentation | Markdown | Defines the report contract | Existing workflow file |
| Validation | Python unittest | Checks the report contract | Existing contract test module |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/finish.md` — Implement PASS/FAIL assignment in the behavior-defining workflow instructions and add Verdict between Result and Evidence in the stable template.
- `tests/test_issue_skills.py` — Assert the column order, closed allowed values, and the documented mapping.

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Finish report instructions | Workflow documentation | Defines the per-row verdict and stable report format | 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4 | Existing checklist outcomes (P0) | Markdown contract |
| Finish report contract tests | Validation | Protects the report format and mapping from drift | 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4 | Finish report instructions (P0) | Unittest assertions |

### Finish report instructions
- Intent: Map each checklist row’s existing Result and Evidence to a required Verdict and render the five-column table.
- Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4.
- Contract: Verdict is exactly `PASS` for a successfully completed checklist action. Verdict is exactly `FAIL` for N/A, warning, unchanged, failed, incomplete, or missing outcomes. Every report row has one value.

### Finish report contract tests
- Intent: Assert the table header order and verdict mapping instructions.
- Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4.
- Contract: Existing report-specific assertions are extended; unrelated finish behavior remains covered by existing assertions.

## Testing Strategy
- Contract test: Verify the stable report header order is `#`, `Checklist item`, `Result`, `Verdict`, `Evidence`.
- Contract test: Verify the instructions restrict Verdict values to `PASS` and `FAIL` and define the approved mapping.
- Regression coverage: Keep existing assertions for finish workflow and terminal-only reporting intact.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Column order | Finish report instructions; contract tests | Markdown table | N/A |
| 1.2 | One allowed value per row | Finish report instructions; contract tests | Verdict cell | N/A |
| 1.3 | No other or blank values | Finish report instructions; contract tests | Verdict cell | N/A |
| 2.1 | Successful completion maps to PASS | Finish report instructions; contract tests | Result/Evidence to Verdict rule | N/A |
| 2.2 | N/A, warning, unchanged, failed, incomplete, or missing maps to FAIL | Finish report instructions; contract tests | Result/Evidence to Verdict rule | N/A |
| 2.3 | Apply the rule to every row | Finish report instructions; contract tests | Workflow guidance | N/A |
| 2.4 | Ambiguous evidence maps to FAIL | Finish report instructions; contract tests | Result/Evidence to Verdict rule | N/A |
