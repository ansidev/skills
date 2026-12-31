# Brief: ask-39-finish-auto-approval

## Problem
`kp-issue finish` documents `-y` as skipping only the plan confirmation, but in practice the knowledge review gate (`Approve knowledge` / `Revise knowledge` / `Reject knowledge` via `ask_user_question`) and the separate closure confirmation are still always asked, even when `-y` is passed. `--yes` is not recognized at all. So passing `-y`/`--yes` does not actually run the finish workflow to completion without user prompts.

## Current State
- `skills/kp-issue/commands/finish.md` documents `-y` as skipping only the plan confirmation (step 1.1) and asserts both the knowledge review gate and closure confirmation are pre-approved "whether or not `-y` is given" — yet the prompts still fire.
- `--yes` is not a recognized flag.
- No path records `Approve knowledge` or `Approved before closing issue` as pre-approved decisions with who/timestamp/template/scope.
- Contract tests in `tests/test_issue_skills.py` (`test_kp_issue_finish_document_contract`, `test_kp_issue_finish_knowledge_review_gate_blocks_closure`) reflect the old prompt-required behavior.

## Desired Outcome
When the user passes `--yes` or `-y`, `kp-issue finish` must not ask any confirmation prompt (plan, knowledge review, closure) and must run the merge/cancel workflow to completion using recorded pre-approved knowledge and closure decisions. Without either flag, existing behavior is unchanged (knowledge review gate Approve/Revise/Reject plus closure confirmation required).

## Approach
Update `skills/kp-issue/commands/finish.md` only — no host-runtime, git, or kanpal behavior changes:
1. Parsing rules: recognize both `--yes` and `-y` in any argument position; set `AUTO_YES=true` when either is present. Update the invocation line and argument table.
2. With `AUTO_YES=true` and all required inputs present (`--issue`, and `--base` unless `--cancel`): skip the plan confirmation; skip the knowledge review gate prompt by recording `Approve knowledge` (who, timestamp, template, scope keywords); skip the closure confirmation by recording `Approved before closing issue` (issue key, timestamp); set status `done` without asking; still show the draft knowledge and detected scope for visibility only.
3. Missing information (missing `--issue`/`--base`, unstaged/untracked changes, unresolvable rebase conflict, failed fast-forward, dirty checkout/worktree, branch git refuses to delete, unknown repo path) still requires user confirmation; `--yes`/`-y` never authorizes forbidden forced operations (Rule 6).
4. Without `--yes`/`-y`: preserve existing behavior — knowledge review gate via `ask_user_question` (Approve/Revise/Reject) plus separate closure confirmation; `Revise` loops, `Reject` halts without writing knowledge or changing status.
5. Update Rule 11, Knowledge recording step 4, Knowledge review gate, Merge workflow steps 5.2/5.3/8, and closeout report template rows 6/7 to cover both flag and no-flag paths.
6. Update contract tests in `tests/test_issue_skills.py` and any repo docs describing finish confirmations if affected.

## Scope
- **In**: parsing of `--yes`/`-y`, recording both pre-approvals, skipping all three prompts under `AUTO_YES`, spec metadata rows 6/7, contract test updates.
- **Out**: changing host-runtime adapter operations, kanpal status transitions outside this skill, forced operations forbidden in Rule 6, creating any report file (`CLOSEOUT_REPORT.md` is N/A).

## Boundary Candidates
- Parsing layer (`--issue`, `--base`, `--cancel`, `--yes`/`-y` in any order).
- Knowledge recording step 4 (pre-approved knowledge approval record).
- Knowledge review gate (show draft for visibility; record pre-approved decision; no prompt).
- Merge workflow steps 5.2/5.3/8 (skip closure confirmation; set status `done` only after evidence).
- Closeout report template rows 6/7 (knowledge, knowledge review gate).
- Contract tests in `tests/test_issue_skills.py`.

## Out of Boundary
- New host-runtime operations, new git/kanpal commands, new skills.
- Any file write beyond `finish.md` and `tests/test_issue_skills.py` (and affected docs).

## Upstream / Downstream
- **Upstream**: `kp-issue` dispatch skill (this repository), `skills/kp-issue/commands/finish.md`, `tests/test_issue_skills.py`.
- **Downstream**: any operator running `/kp-issue finish --yes` or `-y`; issue status transitions to `done`.

## Existing Spec Touchpoints
- **Extends**: `knowledge-recording-improvements` (knowledge review gate, pre-approved approvals, lessons learned).
- **Adjacent**: none — no overlap with other `docs/specs/*` boundaries.

## Constraints
- `--yes`/`-y` never authorizes forced operations forbidden in Rule 6 (no `--force` worktree removal, no `git branch -D`, no rebase abort without user confirmation).
- No `ask_user_question` call for plan, knowledge review, or closure when `AUTO_YES=true`.
- No `CLOSEOUT_REPORT.md` file is written; all output to terminal only.
- Tests: all finish-specific contract tests named `test_kp_issue_finish_*` in `tests.test_issue_skills.IssueSkillBehaviorTests` must pass.