# Implementation Plan

- [ ] 1. Implement finish auto-approval behavior by contract slice
- [x] 1.1 Integration task: coordinate parsing/plan assertions with workflow behavior
  - First add contract assertions for equivalent `--yes`/`-y` behavior in any argument position, false auto-approval state when neither flag appears, the `--cancel` exception for `--base`, and questions for missing or valueless issue input and missing required base input.
  - Assert auto mode states the plan and continues without a confirmation call, while no-flag mode still asks for plan confirmation.
  - Run the focused parsing/plan contract check and capture its expected assertion failure against the current workflow.
  - Then update the invocation, argument definitions, and parsing behavior so auto mode states the plan and continues without the plan prompt when required inputs are present.
  - Observable completion: the focused contract check passes and both flag and required-input paths are explicit in the finish workflow.
  - _Boundary: Finish workflow instructions, Finish contract tests_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.5, 3.1, 3.2_

- [x] 1.2 Integration task: coordinate knowledge assertions with workflow behavior
  - First add contract assertions that auto mode shows the draft and detected scope without a prompt, records `Approve knowledge` with approver, timestamp, template, and scope keywords, then writes without asking.
  - Keep assertions for no-flag Approve/Revise/Reject behavior, including rejection without knowledge write or status change; cover Rule 11, Knowledge recording step 4, Knowledge review gate, Merge workflow step 5.2, and closeout report row 6.
  - Run the focused knowledge-review contract check and capture its expected assertion failure against the current workflow.
  - Then update the knowledge-review behavior for both flag paths.
  - Observable completion: the focused knowledge-review check passes with the auto-approval evidence and interactive outcomes covered.
  - _Boundary: Finish workflow instructions, Finish contract tests_
  - _Depends: 1.1_
  - _Requirements: 2.2, 2.4, 2.5, 4.1, 4.2, 4.4, 5.1_

- [x] 1.3 Integration task: coordinate closure/safety assertions with workflow behavior
  - First add contract assertions that auto mode records `Approved before closing issue` with issue key and timestamp before `done`, omits the closure prompt, and preserves the separate no-flag closure confirmation.
  - Cover Rule 11, Merge workflow steps 5.3/8, and closeout report row 7. Assert that unstaged/untracked changes, unresolved rebase conflict, failed fast-forward, dirty main checkout/worktree, branch deletion refusal, and unknown repository path still require user input; forbidden forced operations remain unauthorized.
  - Run the focused closure contract check and capture its expected assertion failure specifically for missing auto-closure behavior.
  - Then update closure and safety behavior while preserving the Rule 6 limits on forced worktree removal, forced branch deletion, and automatic rebase abort.
  - Observable completion: the focused closure check passes and approval ordering and each named safety exception are explicit.
  - _Boundary: Finish workflow instructions, Finish contract tests_
  - _Depends: 1.2_
  - _Requirements: 2.3, 2.5, 3.3, 3.4, 4.3, 4.4, 5.1_

- [ ] 2. Integrate and validate the finish contract
- [ ] 2.1 Integration task: reconcile instruction and test coverage
  - Compare the complete finish workflow with contract assertions for parsing, plan, knowledge, closure, required-input, and unsafe-state paths.
  - Resolve any mismatch between documented behavior and its contract assertions within the approved boundary.
  - Observable completion: each acceptance path in requirements 1–4 has matching workflow behavior and a corresponding contract assertion.
  - _Boundary: Finish workflow instructions, Finish contract tests_
  - _Depends: 1.3_
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 5.1_

- [ ] 2.2 Run scoped integration validation
  - Run the scoped unittest class specified by acceptance criterion 5.2 after workflow behavior and contract assertions are integrated.
  - Inspect passing assertions and confirm they explicitly exercise `--yes`, `-y`, and the no-flag path, including required knowledge review and separate closure confirmation.
  - Resolve failures caused by the approved behavior and rerun the scoped unittest class.
  - Observable completion: the scoped unittest class exits successfully with zero failures across both flag spellings and the no-flag path.
  - _Boundary: Finish contract tests_
  - _Depends: 2.1_
  - _Requirements: 5.1, 5.2_
