# Implementation Plan

- [x] 1. Add ASK-61-supported direct handoff to issue planning
- [x] 1.1 Recognize explicit Path B and report the no-spec rationale
  - Confirm the supported ASK-61 mode exists before advertising it; stop if unavailable.
  - Select no-spec behavior only for explicit Path B; fail closed for missing, failed, or ambiguous discovery.
  - Report that no specification was created and include the rationale.
  - Observable completion: explicit Path B produces the no-spec outcome and rationale only when supported; uncertain discovery does not advance status.
  - _Boundary: Plan Workflow_
  - _Requirements: 1.1, 1.3, 1.4_
- [x] 1.2 Preserve assignment and verify the Path B status handoff
  - Preserve or establish assignment before transition to todo.
  - Verify final todo status; report actual status on assignment, transition, or verification failure without claiming completion.
  - Observable completion: the completed handoff reports verified todo; failures report actual status and do not claim completion.
  - _Boundary: Plan Workflow_
  - _Requirements: 2.1, 2.2, 2.6_
- [x] 1.3 (P) Add regression assertions for both planning routes and failure outcomes
  - Assert explicit Path B reporting and fail-closed discovery behavior.
  - Assert status failures report actual status; assert spec approval gates and existing start question.
  - Observable completion: assertions distinguish both routes and the named failure cases.
  - _Boundary: Workflow Assertions_
  - _Requirements: 1.1, 1.3, 2.1, 2.2, 2.6, 3.1, 3.2_

- [x] 2. Synchronize and verify the installed planning workflow copy
- [x] 2.1 Integrate the canonical and repository-maintained planning workflow copies
  - Synchronize the repository-maintained installed workflow copy with the canonical workflow.
  - Keep both copies within the Plan Workflow boundary and match their Path B and spec-backed behavior.
  - Observable completion: canonical and repository-maintained installed workflows have identical handoff behavior.
  - _Boundary: Plan Workflow_
  - _Depends: 1.1, 1.2_
  - _Requirements: 3.3_

- [x] 3. Repair and validate skill inventory parity
- [x] 3.1 Keep dependency inventory parity assertions aligned with local skill directories and config.yaml
  - Verify summary rows and per-skill headings match local inventory, and reported counts/configured states match sources.
  - Observable completion: parity assertions verify rows, headings, counts, and configured-state distinctions against current repository sources.
  - _Boundary: Workflow Assertions_
  - _Requirements: 4.1, 4.2_

- [x] 4. Add and verify the Path B start choice
- [x] 4.1 Integrate the post-todo Path B choice with its workflow regression test
  - First update or add assertions that fail while the Path B question is absent: the no-spec rationale report and final `todo` verification precede the question, and transition or final-status failure means no question.
  - Then add one structured `ask_user_question` question for `/kp-issue start <issue-key> --no-spec`, with Yes first and `Recommended:`, plus No and Other.
  - Observable completion: the assertions pass, and the question appears only after the successful Path B handoff postconditions.
  - _Boundary: Plan Workflow, Workflow Assertions_
  - _Depends: 1.1, 1.2_
  - _Requirements: 2.2, 2.3, 2.6_
- [x] 4.2 Integrate explicit-Yes routing with response regression tests
  - First add assertions that fail until the response policy is explicit, covering No, Other, cancellation, no answer, tool failure, and unrecognized answers as no-start outcomes.
  - Then invoke `/kp-issue start <issue-key> --no-spec` only after recognized explicit Yes; leave implementation available for later after every other response.
  - Observable completion: the assertions pass, and only recognized explicit Yes invokes the no-spec start command.
  - _Boundary: Plan Workflow, Workflow Assertions_
  - _Depends: 4.1_
  - _Requirements: 2.4, 2.5_

- [x] 5. Preserve and verify adjacent planning routes
- [x] 5.1 Assert retained planning behavior for Paths A, C, D, and E and fail-closed outcomes
  - Assert Paths A, C, D, and E retain their applicable spec-based planning behavior: Path A updates its existing specification without creating a duplicate; Paths C, D, and E follow their applicable discovery-defined specification generation and approval flow.
  - Assert approved requirements, design, and tasks still precede the applicable spec-backed `todo` transition and the existing `/kp-issue start <issue-key>` prompt for all four paths.
  - Assert missing, failed, or ambiguous discovery and status failures do not prompt or invoke start.
  - Observable completion: assertions explicitly cover retained spec-based behavior for Paths A, C, D, and E, plus the named failure outcomes.
  - _Boundary: Workflow Assertions_
  - _Depends: 4.1, 4.2_
  - _Requirements: 1.2, 1.3, 2.6, 3.1, 3.2_
- [x] 5.2 Verify repository-owned workflow mirror parity
  - Add contract assertions for the overview's Path B and spec-backed routes, and verify whether any other repository-owned mirrors need synchronization; leave global installed skill directories untouched.
  - Observable completion: assertions show the overview matches the canonical workflow, and inventory evidence identifies any other in-scope mirrors.
  - _Boundary: Plan Workflow, Workflow Assertions_
  - _Depends: 5.1_
  - _Requirements: 3.3_

## Implementation Notes

- **Separate audit artifacts**: `review-evidence.md` contains the independent task-review verdicts; `kanpal-status.json` is a fresh `get_issue`/status-history snapshot captured at `2027-01-02T14:06:47Z`.

### Independent review artifacts
- **Task 4.1 — APPROVED**: reviewer verified rationale/final-`todo` order, status-failure suppression, and Yes-first `Recommended:` wording; boundary was within scope, RED evidence was verified, and the reviewer ran the 172-test suite with no blocking findings.
- **Task 4.2 — APPROVED**: initial reviewer verified explicit-Yes-only routing, all non-Yes no-start outcomes, and spec-backed Step 8.6. After the Rule 9 correction, a fresh reviewer approved the path-scoped gate; its report recorded `Boundary: WITHIN`, `Boundary audit: CLEAN`, `RED phase: VERIFIED`, and no blocking findings. That reviewer did not rerun tests; parent evidence is direct Rule 9 test 1/1, focused module 64/64, full suite 176/176, and `git diff --check` exit 0.
- **Task 5.1 — APPROVED**: reviewer verified Path A no-duplicate behavior, C/D/E discovery/approval flow, approval-before-transition ordering, and fail-closed discovery/status cases; focused 62 and full 174 tests passed with no blocking findings.
- **Task 5.2 — APPROVED**: reviewer verified the overview’s Path B and spec-backed routes, non-Yes no-start outcomes, repository mirror inventory, and boundary; focused 63 and full 175 tests passed with no blocking findings.

### Raw task review reports

#### Task 4.1
```text
## Review Verdict
- VERDICT: APPROVED
- TASK: 4.1 — Integrate the post-todo Path B choice with its workflow regression test
- MECHANICAL_RESULTS:
  - Tests: PASS — full unittest command exited 0; 172 tests
  - TBD/TODO grep: CLEAN
  - Secrets grep: CLEAN
  - Static checks: SPOT_CHECKED
  - Boundary: WITHIN
  - Boundary audit: CLEAN
  - RED phase: VERIFIED — original focused test failed because the Path B question was absent
- FINDINGS: None
- REMEDIATION: None
- SUMMARY: Rationale and final todo verification precede the Path B question; the failure gate, Yes-first ordering, and Recommended description are covered.
```

#### Task 4.2 (initial review)
```text
## Review Verdict
- VERDICT: APPROVED
- TASK: 4.2 — Integrate explicit-Yes routing with response regression tests
- MECHANICAL_RESULTS:
  - Tests: PASS — full unittest command exited 0; 172 tests
  - TBD/TODO grep: CLEAN
  - Secrets grep: CLEAN
  - Static checks: PASS — git diff --check exited 0
  - Boundary: WITHIN
  - Boundary audit: CLEAN
  - RED phase: VERIFIED — focused failure demonstrated the explicit-Yes rule was missing
- FINDINGS: None
- REMEDIATION: None
- SUMMARY: Only recognized explicit Yes invokes the no-spec start command; non-Yes responses do not start, and spec-backed Step 8.6 remains intact.
```

#### Task 5.1
```text
## Review Verdict
- VERDICT: APPROVED
- TASK: 5.1 — Assert retained spec-backed planning behavior and fail-closed discovery/status behavior
- MECHANICAL_RESULTS:
  - Tests: PASS — focused 62 tests; full 174 tests
  - TBD/TODO grep: CLEAN
  - Secrets grep: CLEAN
  - Static checks: SPOT_CHECKED
  - Boundary: WITHIN
  - Boundary audit: CLEAN
  - RED phase: N/A — preservation coverage only
- FINDINGS: No blocking findings
- REMEDIATION: None
- SUMMARY: Paths A, C, D, and E and the discovery/status failure gates are covered.
```

#### Task 5.2
```text
## Review Verdict
- VERDICT: APPROVED
- TASK: 5.2 — Synchronize and verify repository-owned workflow mirrors
- MECHANICAL_RESULTS:
  - Tests: PASS — focused 63 tests; full 175 tests
  - TBD/TODO grep: CLEAN
  - Secrets grep: CLEAN
  - Static checks: PASS — git diff --check exited 0
  - Boundary: WITHIN
  - Boundary audit: CLEAN
  - RED phase: VERIFIED — initial focused test failed because the Path B choice was absent from the overview
- FINDINGS: None
- REMEDIATION: None
- SUMMARY: The overview and contract assertions match Path B and spec-backed routes; no additional repository-owned mirror needs synchronization.
```

### Verification and state records
- **Full verification**: `PYTHONPYCACHEPREFIX=/tmp/ask65-goal-pycache python3 -m unittest discover -s tests -p 'test_*.py'` returned `Ran 176 tests` and `OK`. `git diff --check` exited 0; placeholder and credential-pattern scans had no matches.
- **Repository mirror inventory**: `git ls-files` returned `skills/kp-issue/commands/plan.md` and `docs/skills/kp-issue/workflow.md`; `find` found no additional repository command copy. The overview matches the canonical Path B and spec-backed routes. No global installed skill directories were modified.
- **Kanpal record**: fresh `get_issue` returned `key=ASK-65`, `status=in-review`, `updated_at=2027-01-02T13:16:47Z`. `get_issue_status_history` returned the latest row `in-progress` → `in-review` at `2027-01-02T13:16:47Z`.

### Task 4.2 Rule 9 re-review artifact

The independent reviewer returned this task-local verdict after inspecting the current Rule 9 and regression assertion:

```text
## Review Verdict
- VERDICT: APPROVED
- TASK: 4.2 — Integrate explicit-Yes routing with response regression tests
- MECHANICAL_RESULTS:
  - Tests: NOT RUN — the focused test and full suite were not independently run in this review.
  - TBD/TODO grep: CLEAN for the task4.2-scoped changes.
  - Secrets grep: CLEAN for the task4.2-scoped changes.
  - Static checks: SPOT_CHECKED — Markdown workflow text and a Python contract assertion.
  - Boundary: WITHIN — canonical planner and Rule 9 regression assertion only.
  - Boundary audit: CLEAN — no new cross-boundary behavior.
  - RED phase: VERIFIED — the original broad Rule 9 failed the path-scoped assertion.
- FINDINGS:
  - No blocking findings. Rule 9 separately preserves the spec-backed todo plus explicit-Yes gate and limits Path B invocation to recognized explicit Yes.
- REMEDIATION: None.
- SUMMARY: The correction preserves both the spec-backed gate and Path B no-start behavior for every non-Yes response.
```

Parent verification after that review: direct Rule 9 test passed (1 test); focused module passed 64 tests; full suite passed 176 tests; `git diff --check` exited 0.

### Kanpal status evidence snapshot

```json
{
  "key": "ASK-65",
  "id": "01a2d0cd-5f06-781e-a4d9-8bddc3f591fc",
  "current_status": "in-review",
  "updated_at": "2027-01-02T13:16:47Z",
  "latest_history": {
    "from_status": "in-progress",
    "to_status": "in-review",
    "changed_at": "2027-01-02T13:16:47Z"
  }
}
```
