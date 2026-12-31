# Brief: finish-verdict-column

## Problem
Maintainers and operators reading `kp-issue finish` closeout reports cannot see a concise PASS/FAIL judgment for each checklist item; they must infer it from the Result and Evidence columns.

## Current State
The stable closeout report table in `skills/kp-issue/commands/finish.md` has `#`, `Checklist item`, `Result`, and `Evidence` columns. The report guidance requires evidence or an explicit N/A result for every checklist item, and contract tests assert parts of this format.

## Desired Outcome
The report table includes a `Verdict` column immediately after `Result`. Verdict values are exactly `PASS` or `FAIL`. PASS means the checklist item completed successfully; FAIL covers N/A, warning, unchanged, failed, incomplete, or missing outcomes. The workflow instructions and report template apply this rule consistently.

## Approach
Update the canonical finish workflow instructions and stable report template, then align contract tests with the required column position, allowed values, and result-to-verdict rule. A separate spec keeps this requirement independently reviewable from the completed ASK-39 auto-approval work.

## Scope
- **In**: Verdict semantics and consistent use in the finish workflow and closeout report format.
- **Out**: Changing closeout operations, checklist contents, knowledge handling, status transitions, or report persistence.

## Boundary Candidates
- Per-checklist-item completion judgment.
- Stable Markdown table format and its contract coverage.

## Out of Boundary
- Reworking the closeout workflow or auto-approval behavior.
- Changing what evidence each checklist item requires.

## Upstream / Downstream
- **Upstream**: Existing closeout checklist results and evidence from `kp-issue finish`.
- **Downstream**: Operators reading closeout reports and tests that validate the finish skill contract.

## Existing Spec Touchpoints
- **Extends**: None; ASK-39’s completed auto-approval spec does not define this Verdict requirement.
- **Adjacent**: `.kiro/specs/ask-39-finish-auto-approval/` and `tests/test_issue_skills.py`; retain their established behavior and update only report-related contract expectations as needed.

## Constraints
Verdict must be exactly `PASS` or `FAIL`; the column must appear immediately next to `Result`. PASS applies only to successfully completed checklist items; N/A, warning, unchanged, failed, incomplete, and missing outcomes are FAIL. No new report file is introduced.
