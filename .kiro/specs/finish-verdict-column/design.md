# Technical Design: finish-verdict-column

## Overview
This change defines a per-row `Verdict` in the `kp-issue finish` closeout report. Maintainers and operators can distinguish success on the first attempt, success after reconciliation, and an outcome that did not reach successful final completion.

The canonical finish workflow remains the behavior-defining surface. Its existing contract test protects the report shape and verdict mapping; no runtime component or dependency is added.

### Goals
- Keep `Verdict` immediately after `Result` in the stable report table.
- Define exactly three allowed outcomes and apply the same mapping to every checklist row.
- Require evidence for reconciled success to identify both the initial failure and successful reconciliation.
- Preserve existing Result values, closeout operations, and ASK-39 auto-approval behavior.

### Non-Goals
- Change closeout actions, checklist contents, evidence collection, knowledge handling, status transitions, or persistence.
- Add a report renderer, runtime component, library, or external integration.

## Boundary Commitments

### This Spec Owns
- The allowed verdict values and the mapping from first-attempt and final outcomes.
- The stable report column order and the final row-level verdict contract.
- Contract coverage for the finish workflow instructions and report template.

### Out of Boundary
- How closeout operations run or how reconciliation is performed.
- Existing Result values and the collection of Result or Evidence data.
- Report persistence and the completed ASK-39 auto-approval behavior.

### Allowed Dependencies
- Existing checklist outcomes and evidence available to the `kp-issue finish` workflow.
- The canonical `skills/kp-issue/commands/finish.md` instructions and the existing `tests/test_issue_skills.py` contract test module.

### Revalidation Triggers
- Adding, removing, or renaming a verdict value.
- Changing what establishes successful final completion or reconciled success.
- Reordering report columns or changing checklist rows in a way that affects verdict assignment.
- Introducing a runtime report renderer or changing report persistence.

## Architecture

### Existing Architecture Analysis
The `kp-issue finish` workflow is driven by the canonical skill instructions. The closeout report is a stable Markdown template, and the Python unittest module asserts its structure and documented mapping. There is no separate service or runtime report generator in this feature boundary.

### Architecture Pattern & Boundary Map
- **Selected pattern:** Extend the existing workflow contract and its contract test.
- **Boundary:** `finish.md` owns verdict semantics and the report template; `test_issue_skills.py` protects those contracts.
- **Dependency direction:** The workflow uses existing checklist outcomes and evidence. The test reads the workflow contract. No new dependency points or shared ownership are introduced.
- **Steering compliance:** No `.kiro/steering/` directory was present during discovery, so project-specific product, technology, and structure guidance could not be consulted. The design follows the repository's existing workflow and test surfaces.

```mermaid
flowchart TD
    Outcome[Checklist outcome and evidence] --> First{First attempt succeeds with evidence}
    First -->|Yes| Pass[PASS]
    First -->|No| Reconciled{Reconciliation establishes final completion}
    Reconciled -->|Yes| Evidence[Evidence states initial failure and reconciliation success]
    Evidence --> FTP[FAIL_THEN_PASS]
    Reconciled -->|No| Fail[FAIL]
```

The slash-separated values in the stable template are alternatives for the workflow author. Each completed report row replaces them with exactly one allowed verdict.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Workflow contract | Existing Markdown skill | Defines verdict rules and stable report template | No new package or runtime behavior |
| Validation | Existing Python `unittest` suite | Checks column order, allowed values, mapping, and evidence guidance | Uses the repository's current test setup |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/finish.md` — Defines the three verdict outcomes, applies them to every row, and states the Evidence requirement for reconciled success.
- `tests/test_issue_skills.py` — Verifies the stable column order, closed verdict enumeration, mapping text, and row template values.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Columns appear in the required order | Finish report instructions; contract test | Markdown table | N/A |
| 1.2 | Each completed row uses exactly one allowed value | Finish report instructions; contract test | Verdict cell | Verdict mapping |
| 1.3 | No other, combined, or blank final verdict is allowed | Finish report instructions; contract test | Verdict cell | Verdict mapping |
| 2.1 | First-attempt success with evidence maps to PASS | Finish report instructions; contract test | Result and Evidence to Verdict rule | First-attempt success |
| 2.2 | Successful reconciliation after initial failure maps to FAIL_THEN_PASS | Finish report instructions; contract test | Result and Evidence to Verdict rule | Reconciled success |
| 2.3 | Unsuccessful final outcomes or insufficient evidence map to FAIL | Finish report instructions; contract test | Result and Evidence to Verdict rule | Unsuccessful final outcome |
| 2.4 | Reconciled success evidence states both outcomes | Finish report instructions; contract test | Evidence cell | Reconciled success |
| 2.5 | The same rule applies to every checklist row | Finish report instructions; contract test | Workflow guidance and table template | All checklist rows |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Finish report instructions | Workflow contract | Defines row verdict semantics and stable report format | 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5 | Existing checklist outcomes and evidence (P0) | Markdown report contract |
| Finish report contract test | Validation | Detects drift in report structure and verdict guidance | 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5 | Finish report instructions (P0) | Python unittest assertions |

### Finish report instructions
- **Intent:** Convert each checklist item's observed first-attempt and final outcome into one report verdict.
- **Contract:** `PASS` means first-attempt success with evidence; a warning explicitly resolved on that first attempt does not prevent `PASS` when evidence establishes success. `FAIL_THEN_PASS` means the first attempt failed and reconciliation established final completion; Evidence states both facts. `FAIL` means successful final completion was not established, including N/A, unresolved warning, unchanged, failed, incomplete, missing, or insufficient evidence.
- **Row invariant:** Each completed report row contains exactly one of the three values. The template's listed alternatives are replaced in the final report.
- **Ownership:** Existing closeout operations continue to own their outcomes and evidence; the instruction contract owns only how those facts map to Verdict.

### Finish report contract test
- **Intent:** Protect the report shape and documented mapping from drift.
- **Contract:** Assert exact column order, the closed three-value enumeration, first-attempt/reconciliation/final-failure guidance, the Evidence requirement for `FAIL_THEN_PASS`, and consistent row template values.
- **Scope:** Keep existing assertions for unrelated finish behavior and ASK-39 compatibility intact.

## Testing Strategy

- Verify the stable table header is exactly `#`, `Checklist item`, `Result`, `Verdict`, `Evidence`, in that order (1.1).
- Verify the allowed set is exactly `PASS`, `FAIL`, and `FAIL_THEN_PASS`; final report rows cannot contain another, combined, or blank verdict (1.2, 1.3).
- Verify first-attempt success with supporting evidence maps to `PASS` (2.1).
- Verify an initial failure followed by reconciliation that establishes final completion maps to `FAIL_THEN_PASS`, and Evidence states both outcomes (2.2, 2.4).
- Verify N/A, unresolved warning, unchanged, failed, incomplete, missing, and insufficient final evidence map to `FAIL` (2.3).
- Verify workflow guidance applies the mapping to every checklist row and preserves existing closeout behavior (2.5).

## Open Questions / Risks

- Verdict assignment depends on the evidence available to the workflow operator. When the evidence does not establish final success after reconciliation, the contract resolves the uncertainty to `FAIL`.