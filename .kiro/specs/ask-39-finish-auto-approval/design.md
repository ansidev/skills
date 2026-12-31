# Design: ask-39-finish-auto-approval

## Overview

This change makes `/kp-issue finish --yes` and `-y` consistently skip confirmation prompts when required inputs are present. Operators can run the documented finish flow with explicit auto-approval while the non-flag path retains the knowledge review and closure gates.

The change is limited to the canonical finish instructions and their contract tests. The workflow remains instruction-driven; no runtime or application code is introduced. The closeout report also gains a `Verdict` column immediately after `Result`, with `PASS` reserved for strict success and `FAIL` for every other outcome, including warnings.

### Goals
- Recognize `--yes` and `-y` equivalently, in any argument position.
- Skip plan, knowledge-review, and closure prompts only when `AUTO_YES=true` and the required arguments are present.
- Preserve safe stops and the existing no-flag review behavior.
- Keep approval records and the user-visible knowledge draft in the closeout evidence.
- Add a strict verdict to every closeout checklist operation row, including rows with warning or non-success outcomes.

### Non-Goals
- Change host-runtime behavior, Kanpal APIs, merge mechanics, or knowledge storage.
- Authorize any forced git operation.
- Create a closeout report file.

## Boundary Commitments

### This Spec Owns
- Auto-approval flag parsing, behavior branches, and strict closeout verdict semantics in `skills/kp-issue/commands/finish.md`.
- Contract assertions for the finish instructions in `tests/test_issue_skills.py`.
- The closeout report's `Verdict` column position and per-row PASS/FAIL semantics.

### Out of Boundary
- Implementations of git, Kanpal, host-runtime, or OpenKnowledge operations.
- Changes to other issue skills unless a test or reference proves they directly describe finish confirmations.
- Forced operations prohibited by Rule 6.
- Changes to the meanings of existing `Result` or `Evidence` cells.

### Allowed Dependencies
- Existing `kp-issue finish` instruction flow and `AUTO_YES` state.
- Existing `ask_user_question` behavior for runs without the auto-approval flag and for missing/unsafe information.
- Existing test helpers in `tests/test_issue_skills.py`.

### Revalidation Triggers
- Moving or renaming the canonical finish instruction file.
- Changing the definition of required inputs or the `--cancel` path.
- Changing the approval record fields, closeout checklist, or status transition ordering.
- Changing which outcomes qualify as strict success or the ordering of the `Result` and `Verdict` columns.

## Architecture

### Existing Architecture Analysis

`kp-issue finish` is a Markdown workflow under `skills/kp-issue/commands/finish.md`. It describes parsing, git and Kanpal actions, and confirmation gates. `tests/test_issue_skills.py` checks the instruction contract; this feature changes that contract rather than adding executable behavior.

### Architecture Pattern & Boundary Map

- **Selected pattern:** conditional workflow branches in the existing canonical instruction file.
- **Dependency direction:** contract tests read/assert the skill instructions; the skill instructions describe existing tool operations. No new runtime dependency or abstraction is introduced.
- **Existing patterns preserved:** explicit safe-stop handling, recorded closeout evidence, separate no-flag knowledge and closure prompts.

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/finish.md` — document both flags, define branch behavior, record pre-approvals, and add the `Verdict` column and strict per-row outcome rules.
- `tests/test_issue_skills.py` — assert automatic no-prompt behavior for both flag spellings, preserve no-flag gate behavior, and cover strict verdict semantics including warnings.
- Repository documentation describing finish confirmations — update only if it independently documents the old behavior.

## System Flows

```mermaid
flowchart TD
    Parse[Parse arguments] --> Inputs{Required inputs present}
    Inputs -->|No| Ask[Ask for missing information]
    Inputs -->|Yes| Auto{AUTO_YES enabled}
    Auto -->|Yes| Record[Record pre-approvals and show draft]
    Record --> Complete[Continue workflow without confirmation prompts]
    Auto -->|No| Review[Ask knowledge review]
    Review -->|Revise| Review
    Review -->|Reject| Stop[Stop without writing knowledge or closing]
    Review -->|Approve| ClosePrompt[Ask separate closure confirmation]
    ClosePrompt --> Complete
```

The auto path skips only confirmation prompts. It does not bypass required inputs, unsafe-state decisions, failed operations, or Rule 6 restrictions. The no-flag path keeps the explicit knowledge review and closure prompts.

## Requirements Traceability

| Requirement | Summary | Design elements |
|---|---|---|
| 1.1 | Parse both spellings in any position | finish instruction argument parsing |
| 1.2 | Keep `AUTO_YES` false without either flag | finish instruction default and branch |
| 1.3 | Document both flags | invocation line and argument table |
| 2.1 | Skip plan prompt with required inputs | pre-flight step 1.1 |
| 2.2 | Record knowledge approval without prompt | Knowledge recording step 4 and review gate |
| 2.3 | Record closure approval and close without prompt | Merge workflow step 8 |
| 2.4 | Show draft and detected scope | Knowledge review gate visibility step |
| 2.5 | Make no confirmation tool calls | auto-path contract and tests |
| 3.1 | Ask for missing issue key | parsing rules |
| 3.2 | Ask for missing base when merging | parsing rules |
| 3.3 | Stop/ask on unsafe or failed states | existing safe-stop branches preserved |
| 3.4 | Never authorize forced operations | Rule 6 and auto-approval constraints |
| 4.1 | Preserve review prompt without flags | Knowledge review gate |
| 4.2 | Preserve revise/reject outcomes | Knowledge review gate |
| 4.3 | Preserve separate closure confirmation | Merge workflow step 8 |
| 4.4 | Update all specified instruction sections and report rows | finish instruction edits |
| 5.1 | Update affected finish contract assertions | `tests/test_issue_skills.py` |
| 5.2 | Finish-specific contract tests pass | `test_kp_issue_finish_*` tests in `IssueSkillBehaviorTests` |
| 6.1 | `Verdict` immediately follows `Result` | closeout report template |
| 6.2 | Every checklist operation row has a verdict | closeout report template and contract tests |
| 6.3 | Strict success maps to PASS | verdict rule and contract tests |
| 6.4 | Any non-success, including warning, maps to FAIL | verdict rule and contract tests |
| 6.5 | Rule applies to every operation row | closeout report template and contract tests |

## Components and Interfaces

| Component | Intent | Requirements | Contract |
|---|---|---|---|
| Finish workflow instructions | Define auto and interactive confirmation branches plus strict per-row verdicts | 1.1–4.4, 6.1–6.5 | Markdown instruction contract |
| Finish contract tests | Detect drift in flag parsing, confirmation behavior, and verdict semantics | 5.1–5.2, 6.1–6.5 | Python unittest |

### Finish workflow instructions

- **Responsibilities:** parse `--yes` and `-y` wherever found; require `--issue` and, except for cancel, `--base`; set `AUTO_YES`; branch at each confirmation gate; render a `Verdict` cell immediately after `Result` for every closeout operation row.
- **Invariant:** no-flag runs still ask for knowledge review and closure. Auto runs with required inputs make no plan, knowledge, or closure confirmation call.
- **Pre-approval records:** knowledge decision includes `Approve knowledge`, user as pre-approved approver, timestamp, selected template, and scope keywords. Closure decision includes `Approved before closing issue`, issue key, and timestamp. Both are logged in the run report before their dependent write/close actions.
- **Safe stops:** missing inputs and unsafe or failed git states continue to require user input; Rule 6 forced-operation restrictions remain in force.

### Finish contract tests

- Verify `--yes` and `-y` are both documented and equivalent.
- Verify auto mode has no confirmation calls and includes both pre-approval records.
- Verify no-flag mode retains Approve/Revise/Reject and the separate closure confirmation.
- Verify `Verdict` immediately follows `Result`, every checklist operation row has a verdict, strict success maps to `PASS`, and warning or any other non-success outcome maps to `FAIL`.

## Error Handling

Existing workflow stop conditions remain authoritative. Missing inputs, dirty states, rebase conflicts, failed fast-forward, unknown repository paths, and git refusal to delete a branch require user input or stop the workflow. Failed operations are not converted to success by `AUTO_YES`.

## Testing Strategy

Run all finish-specific contract tests named `test_kp_issue_finish_*` in `tests.test_issue_skills.IssueSkillBehaviorTests` after the final instruction and test edits. The assertions must cover the two spellings, no-prompt auto path, approval record fields, unchanged no-flag review behavior, `Verdict` column adjacency, a strict-success PASS, a warning-triggered FAIL, and FAIL for other non-success outcomes across every row.
