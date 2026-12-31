# Requirements Document

## Introduction (Input)

The `/kp-issue finish` skill documents `-y` as skipping only the plan confirmation, but the knowledge review gate (`Approve knowledge` / `Revise knowledge` / `Reject knowledge` via `ask_user_question`) and the separate closure confirmation are still always asked, even when `-y` is passed. `--yes` is not recognized at all. As a result, passing `-y`/`--yes` does not run the finish workflow to completion without user prompts, contradicting the documented behavior in `skills/kp-issue/commands/finish.md`.

## Boundary Context

- **In scope**: parsing of `--yes`/`-y` (equivalent auto-approval flags in any argument position), recording both pre-approvals (`Approve knowledge` with who/timestamp/template/scope keywords; `Approved before closing issue` with issue key/timestamp), skipping all three prompts (plan confirmation, knowledge review gate, closure confirmation) under `AUTO_YES=true` when all required inputs are present, showing draft knowledge and detected scope for visibility only, updating Rule 11, Knowledge recording step 4, Knowledge review gate, Merge workflow steps 5.2/5.3/8, and closeout report template rows 6/7 to cover both flag and no-flag paths, and adding strict PASS/FAIL verdicts to every closeout checklist operation row.
- **Out of scope**: changing host-runtime adapter operations or behavior, changing kanpal status transitions outside this skill, forcing any operation forbidden in Rule 6 (no `--force` worktree removal, no `git branch -D`, no rebase abort without user confirmation), creating any report file (`CLOSEOUT_REPORT.md` is N/A; all output goes to terminal only), or changing the meaning of existing Result and Evidence values.
- **Adjacent expectations**: `skills/kp-issue/commands/finish.md` remains the single canonical instruction set for finish; the `kp-issue` dispatch skill routes to it unchanged; contract tests in `tests/test_issue_skills.py` reflect the updated behavior.

## Requirements

### Requirement 1: Recognize `--yes` and `-y` as auto-approval flags

**Objective:** As an operator of `kp-issue finish`, I want `--yes` and `-y` to be parsed as equivalent auto-approval flags in any argument position, so that `AUTO_YES=true` is set reliably regardless of where the flag appears.

#### Acceptance Criteria

1.1 WHEN `--yes` or `-y` is present anywhere in the invocation, `kp-issue finish` shall set `AUTO_YES=true`.
1.2 WHEN neither `--yes` nor `-y` is given, `AUTO_YES` shall be false and existing confirmation behavior is preserved.
1.3 The invocation line and argument table in `skills/kp-issue/commands/finish.md` shall document both `--yes` and `-y`.

### Requirement 2: Skip all confirmation prompts under `AUTO_YES`

**Objective:** As an operator passing `--yes`/`-y` with all required inputs present (`--issue`, and `--base` unless `--cancel`), I want no confirmation prompt to be asked, so the finish workflow runs to completion using recorded pre-approved decisions.

#### Acceptance Criteria

2.1 WHEN `AUTO_YES=true` and all required inputs are present, the plan confirmation (Merge workflow step 1.1) shall be skipped; the plan shall be stated and execution continues.
2.2 WHEN `AUTO_YES=true`, the knowledge review gate prompt shall not be asked; `Approve knowledge` shall be recorded as pre-approved (who: user, timestamp, template, scope keywords) and the knowledge document shall be written without asking.
2.3 WHEN `AUTO_YES=true`, the closure confirmation prompt shall not be asked; `Approved before closing issue` shall be recorded as pre-approved (issue key, timestamp) and status shall be set to `done` without asking.
2.4 WHEN `AUTO_YES=true`, the drafted knowledge and detected scope shall still be shown to the user for visibility only, with no prompt.
2.5 WHEN `AUTO_YES=true`, no `ask_user_question` call shall be made for plan, knowledge review, or closure.

### Requirement 3: Require user input when information is missing

**Objective:** As an operator, I want `--yes`/`-y` to never bypass prompts for missing or unsafe information, so that unsafe operations are not auto-authorized.

#### Acceptance Criteria

3.1 WHEN `AUTO_YES=true` but `--issue` is missing or has no value, the user shall be asked for the issue key.
3.2 WHEN `AUTO_YES=true` and `--cancel` is not given but `--base` is missing, the user shall be asked for the base branch.
3.3 WHEN `AUTO_YES=true` and unstaged/untracked changes exist, an unresolvable rebase conflict occurs, a fast-forward fails, the checkout/worktree is dirty, git refuses to delete the branch, or the repo path is unknown, the user shall be asked before proceeding.
3.4 `--yes`/`-y` shall never authorize forced operations forbidden in Rule 6 (no `--force` worktree removal, no `git branch -D`, no rebase abort without user confirmation).

### Requirement 4: Preserve existing behavior without `--yes`/`-y`

**Objective:** As an operator not passing `--yes`/`-y`, I want the existing confirmation behavior unchanged, so that Approve/Revise/Reject and the separate closure confirmation still function.

#### Acceptance Criteria

4.1 WHEN neither `--yes` nor `-y` is given, the knowledge review gate shall be asked via `ask_user_question` (`Approve knowledge` / `Revise knowledge` / `Reject knowledge`).
4.2 `Revise` shall loop; `Reject` shall halt without writing knowledge or changing status.
4.3 A separate closure confirmation shall still be required before setting status to `done`.
4.4 Rule 11, Knowledge recording step 4, Knowledge review gate, Merge workflow steps 5.2/5.3/8, and closeout report template rows 6/7 shall cover both the flag and no-flag paths.

### Requirement 5: Contract tests reflect updated behavior

**Objective:** As a maintainer, I want the finish contract tests to assert the new auto-approval behavior, so regressions are caught.

#### Acceptance Criteria

5.1 `tests/test_issue_skills.py` (`test_kp_issue_finish_document_contract`, `test_kp_issue_finish_knowledge_review_gate_blocks_closure`, and any other finish assertions affected) shall be updated to cover both `--yes`/`-y` auto-approval and the no-flag prompt-required path.
5.2 When finish-specific tests are run, all `test_kp_issue_finish_*` contract tests in `tests.test_issue_skills.IssueSkillBehaviorTests` shall pass.

### Requirement 6: Strict closeout verdicts
**Objective:** As an operator reviewing a `kp-issue finish` closeout report, I want each checklist operation to have a strict PASS/FAIL verdict, so that warnings and non-success outcomes are visible as failures.

#### Acceptance Criteria
6.1 WHEN `kp-issue finish` displays the closeout report table, the table shall place a `Verdict` column immediately after `Result`.
6.2 WHEN the closeout report includes a checklist operation row, the report shall include a `Verdict` value for that row.
6.3 WHEN a checklist operation succeeds with no warning or other non-success condition, the report shall show `PASS` in that row's `Verdict` column.
6.4 IF a checklist operation has any outcome other than strict success, including a warning even when the operation otherwise succeeds, the report shall show `FAIL` in that row's `Verdict` column.
6.5 The strict verdict rule shall apply consistently to every checklist operation row in the closeout report.
