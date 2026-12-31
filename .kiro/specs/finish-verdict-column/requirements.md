# Requirements Document

## Introduction
The `kp-issue finish` workflow presents a stable closeout report so maintainers and operators can review each checklist item. Each row’s Verdict communicates whether the item succeeded on its first attempt, succeeded after reconciliation, or did not reach a successful final outcome.

## Boundary Context
- **In scope**: Per-item verdict meaning, the Verdict column’s placement and allowed values, and consistent workflow/report instructions for a failed first attempt followed by successful reconciliation.
- **Out of scope**: Changing closeout actions, checklist contents, evidence collection, reconciliation behavior, knowledge handling, status transitions, or report persistence.
- **Adjacent expectations**: Existing Result values and closeout operations remain unchanged. When reconciliation occurs, Evidence identifies the failed first attempt and the subsequent successful reconciliation. Completed ASK-39 auto-approval behavior is unchanged.

## Requirements

### Requirement 1: Closeout report verdict column
**Objective:** As a maintainer or operator, I want each closeout checklist row to show an explicit verdict, so that I can scan the final outcome and identify reconciled success.

#### Acceptance Criteria
1. When the `kp-issue finish` workflow presents its stable closeout report, the report shall include the columns `#`, `Checklist item`, `Result`, `Verdict`, and `Evidence` in that order.
2. When the report presents a checklist row, the `Verdict` cell shall contain exactly one of `PASS`, `FAIL`, or `FAIL_THEN_PASS`.
3. The report shall not use any other value, combined value, or blank value in a `Verdict` cell.

### Requirement 2: Verdict reflects checklist completion
**Objective:** As a maintainer or operator, I want each verdict to reflect both first-attempt and final outcomes, so that reconciled success is distinguishable from immediate success.

#### Acceptance Criteria
1. When a checklist item succeeds on its first attempt and the evidence establishes success, the `kp-issue finish` report shall show `PASS` for that item. A warning that is explicitly resolved on the first attempt does not prevent `PASS` when the evidence establishes success.
2. When a checklist operation fails on its first attempt but subsequent reconciliation succeeds and establishes final completion, the report shall show `FAIL_THEN_PASS` for that item.
3. When a checklist item does not reach successful final completion, including N/A, unresolved warning, unchanged, failed, incomplete, or missing outcomes, or its evidence does not establish final success after reconciliation, the report shall show `FAIL` for that item.
4. When a report row has the `FAIL_THEN_PASS` verdict, its Evidence cell shall state that the first attempt failed and reconciliation subsequently succeeded.
5. When the workflow instructions describe or render the closeout report, they shall apply the same verdict rule to every checklist row.
