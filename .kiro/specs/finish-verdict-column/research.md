## Summary
- **Feature**: `finish-verdict-column`
- **Discovery Scope**: Simple Addition
- **Key Findings**:
  - The closeout report is a stable Markdown table rendered according to the behavior-defining instructions in `skills/kp-issue/commands/finish.md`.
  - `Verdict` follows `Result`; its closed values distinguish first-attempt success, reconciled success, and unsuccessful final completion.
  - Reconciled success requires Evidence to state that the first attempt failed and reconciliation subsequently succeeded; no new runtime, dependency, persistence, or cross-system contract is needed.

## Research Log

### Existing closeout report contract
- **Context**: Locate the current report output and relevant contract coverage.
- **Sources Consulted**: `skills/kp-issue/commands/finish.md` (closeout checklist, Merge workflow, stable report template); `tests/test_issue_skills.py` (finish report contract tests); `.kiro/specs/finish-verdict-column/requirements.md` (approved three-value verdict contract).
- **Findings**: The skill file is the behavior-defining implementation surface and canonical output shape. Its Result and Evidence content remain available, while Verdict follows Result. PASS means success on the first attempt; FAIL_THEN_PASS means initial failure followed by reconciliation that establishes final completion; FAIL means no successful final completion. Evidence for FAIL_THEN_PASS names both attempts. Tests assert the exact three-value mapping and row template.
- **Implications**: Keep one uniform mapping in the canonical skill instructions and protect it with contract assertions. Do not change closeout operations, existing Result values, or evidence collection.

### Design guidance and repository context
- **Context**: Apply the project’s architecture and discovery guidance before finalizing the design.
- **Sources Consulted**: `kiro-spec-design/rules/design-principles.md`, `design-discovery-light.md`, `design-synthesis.md`, and `design-review-gate.md`.
- **Findings**: The feature is a simple extension of one existing workflow contract. No new component or dependency is needed. The expected `.kiro/steering/` directory is absent, so no product, technology, or structure steering documents were available.
- **Implications**: Keep ownership in the existing workflow and test files, record the missing steering context as a limitation, and use numeric requirements IDs for traceability.

## Synthesis
- **Generalization**: One three-outcome rule applies to every checklist row; reconciled success is a distinct lifecycle outcome, not a row-specific exception.
- **Build vs. adopt**: No library or new component is needed; extend the existing Markdown contract and its tests.
- **Simplification**: Keep the implementation in the canonical instruction file and existing test module, with no abstraction layer or report-generation system.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Update the canonical report contract | Define PASS, FAIL_THEN_PASS, and FAIL semantics in the existing finish workflow/template, with focused contract assertions | Smallest change; keeps one canonical output contract | Every row must distinguish initial success, reconciled success, and unsuccessful final completion | Selected; no new component or dependency |

## Design Decisions

### Decision: Distinguish immediate success from reconciled success
- **Context**: Operators need an explicit per-item judgment that preserves whether success required reconciliation.
- **Alternatives Considered**:
  1. Collapse all final success into `PASS`.
  2. Use a separate allowed verdict for success after a failed first attempt.
- **Selected Approach**: Use `PASS` when the first attempt succeeds with supporting evidence; use `FAIL_THEN_PASS` when the first attempt fails but reconciliation establishes final completion; use `FAIL` when final completion is unsuccessful or evidence is insufficient. Evidence for `FAIL_THEN_PASS` identifies both the first-attempt failure and successful reconciliation.
- **Rationale**: This three-outcome mapping preserves the first-attempt history while applying one rule to every report row.
- **Trade-offs**: N/A, unresolved warnings, unchanged outcomes, and incomplete evidence remain `FAIL`, even when the item was intentionally skipped or partially handled.
- **Follow-up**: Keep the stable template’s allowed values and the contract assertions aligned with this mapping.

## Risks & Mitigations
- A row can be described as N/A for a valid reason yet still show `FAIL`; preserve the requirement and explain it in the workflow instructions.
- A reconciled outcome can be reported as `FAIL_THEN_PASS` only when final completion and both attempt outcomes are established; otherwise use `FAIL`.
- Existing tests may assert the exact table header or cells; update those report-specific assertions while retaining unrelated finish behavior checks.

## References
- `skills/kp-issue/commands/finish.md`
- `tests/test_issue_skills.py`
