# Requirements Document

## Introduction
The `kp-issue finish` workflow presents a stable closeout report so maintainers and operators can review each checklist item. The report currently has no explicit per-item verdict. This feature adds a constrained Verdict value beside each Result so the outcome can be scanned consistently.

## Boundary Context
- **In scope**: Per-item verdict meaning, the Verdict column’s placement and allowed values, and consistent workflow/report instructions.
- **Out of scope**: Changing closeout actions, checklist contents, evidence requirements, knowledge handling, status transitions, or report persistence.
- **Adjacent expectations**: Existing Result and Evidence values remain the basis for judging checklist outcomes. The completed ASK-39 auto-approval behavior is unchanged.

## Requirements

### Requirement 1: Closeout report verdict column
**Objective:** As a maintainer or operator, I want each closeout checklist row to show an explicit verdict, so that I can scan which items completed successfully.

#### Acceptance Criteria
1. When the `kp-issue finish` workflow presents its stable closeout report, the report shall include the columns `#`, `Checklist item`, `Result`, `Verdict`, and `Evidence` in that order.
2. When the report presents a checklist row, the `Verdict` cell shall contain exactly one of `PASS` or `FAIL`.
3. The report shall not use any other value, combined value, or blank value in a `Verdict` cell.

### Requirement 2: Verdict reflects checklist completion
**Objective:** As a maintainer or operator, I want each verdict to follow one consistent rule, so that PASS and FAIL communicate checklist completion reliably.

#### Acceptance Criteria
1. When a checklist item has completed successfully, the `kp-issue finish` report shall show `PASS` for that item.
2. When a checklist item has an N/A, warning, unchanged, failed, incomplete, or missing outcome, the `kp-issue finish` report shall show `FAIL` for that item.
3. When the workflow instructions describe or render the closeout report, the instructions shall apply the same verdict rule to every checklist row.
4. When the Result and Evidence for a checklist item do not establish successful completion, the `kp-issue finish` report shall show `FAIL` for that item.
