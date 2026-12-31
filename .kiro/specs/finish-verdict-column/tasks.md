# Implementation Plan: finish-verdict-column

## Tasks

- [ ] 1. Update closeout verdict guidance and report format
- [x] 1.1 Define the per-row PASS/FAIL rule and insert Verdict between Result and Evidence in the stable report template
  - Every row has exactly one value: PASS or FAIL; successful completion is PASS, while N/A, warning, unchanged, failed, incomplete, missing, or evidence that does not establish success is FAIL.
  - The stable five-column header and row template show Verdict directly after Result.
  - _Boundary: Finish report instructions_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4_

- [ ] 2. Validate the verdict contract
- [ ] 2.1 Extend focused finish report assertions for column order, allowed values, and mapping
  - Tests assert the header order `#`, `Checklist item`, `Result`, `Verdict`, `Evidence`.
  - Tests assert exactly the allowed values and documented PASS/FAIL mapping are present in the workflow contract.
  - Existing unrelated finish workflow assertions remain intact.
  - _Boundary: Finish report contract tests_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4_
