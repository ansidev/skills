# Design Document

## Overview
This feature makes the existing `kp-issue` skill contract clear across supported agents. Users and agents will see each supported invocation form, configured legacy skill names will remain available as thin redirects, confirmation gates will specify a consistent question shape, and `finish` will document short aliases for issue and base arguments.

The implementation remains in skill documents and repository contract tests. It restores the five configured legacy redirect files and isolates the no-marker host-detection test from inherited host markers, asserting the documented `unknown`/`DETECT_FAILED` result; no production runtime behavior or dependency changes.

### Goals
- Document the supported agent-specific invocation forms and skill-loading rule.
- Restore the five configured legacy skill names as thin redirects to the common dispatcher.
- Align every interactive confirmation with the multiple-choice, recommended-first, Other contract.
- Add `-i` and `-b` aliases while preserving finish behavior.
- Keep checks aligned with the user-visible instructions.

### Non-Goals
- Change command routing, host-runtime behavior, Kanpal operations, or issue lifecycle policy.
- Change finish `AUTO_YES` prompt-skipping behavior or its pre-approval records.
- Add a runtime question abstraction, new command, or dependency.

## Boundary Commitments

### This Spec Owns
- Invocation metadata and guidance in the shared `kp-issue` entrypoint.
- The five configured legacy command redirects to the shared dispatcher.
- Confirmation instructions in existing command workflows.
- Finish short-alias documentation and parsing guidance.
- Contract tests for these instructions, aliases, legacy redirects, and deterministic no-marker host-detection behavior.

### Out of Boundary
- Host adapter implementation, Kanpal APIs, and runtime behavior.
- Implementation of issue work after the approved specification handoff.
- Changes to finish auto-approval semantics already covered by ASK-39.

### Allowed Dependencies
- Existing `kp-issue` dispatcher and command workflows.
- The five legacy skill names already marked installed in `config.yaml` and their existing redirect tests.
- The existing skill-dependency inventory that already documents 16 local skills.
- Each supported agent's `ask_user_question` tool and skill-loading mechanism.
- Existing test helpers and `tests/test_issue_skills.py`.

### Revalidation Triggers
- A change to supported agent invocation syntax.
- A new confirmation gate or a change to recognized decision outcomes.
- A change to finish argument parsing, cancellation, or `AUTO_YES` behavior.
- A new command file or a change to dispatcher routing.

## Architecture

### Existing Architecture Analysis
The skill entrypoint routes the command token to one existing command document and passes all remaining tokens unchanged. `config.yaml` already installs five legacy command-skill names as compatibility entrypoints, and `docs/skill-dependencies.md` includes them in its 16-skill inventory. The current checkout lacks those five redirect files, while contract tests already require them. `tests/test_issue_skills.py` also exercises the host-runtime shell adapter; its no-marker detection test inherits a Tern environment from the shared fixture and must isolate the child environment before checking the documented `unknown`/`DETECT_FAILED` result.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Update existing instruction contracts, restore configured thin compatibility redirects, and keep their contract tests deterministic.
- **Responsibility boundary**: The shared skill and five compatibility redirects define user-facing invocation; command Markdown defines workflow confirmations and finish aliases; the Python test file checks these contracts and controls its own runtime-test environment.
- **Existing patterns preserved**: Exact command routing, fail-closed decisions, worktree enforcement, and finish auto-approval branches.
- **No new runtime component or dependency**.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|---|---|---|---|
| Skill instructions | Markdown | Agent-facing invocation and workflow contract | Existing files |
| Contract checks | Python `unittest` | Detect documentation contract drift | Existing test module |

## File Structure Plan

### Modified Files
- `skills/kp-issue/SKILL.md` — list agent-specific invocation conventions and require agent skill-mechanism loading; retain exact dispatcher behavior.
- `skills/kp-issue/commands/new.md` — apply the confirmation shape to draft approval and post-creation planning gate; update the old Other-disabled rule.
- `skills/kp-issue/commands/plan.md` — specify the portable shape for discovery, unknown-context, phase-approval, and final start decisions.
- `skills/kp-issue/commands/finish.md` — add `-i`/`-b` aliases and apply the portable shape to interactive confirmations while preserving auto-approval.
- `skills/kp-issue/commands/rename.md` — make the ambiguous-spec selection question follow the portable multiple-choice instructions when that question is required.
- `skills/kp-issue-new/SKILL.md` — preserve the configured legacy `new` entrypoint as a thin redirect to the common command.
- `skills/kp-issue-plan/SKILL.md` — preserve the configured legacy `plan` entrypoint as a thin redirect to the common command.
- `skills/kp-issue-start/SKILL.md` — preserve the configured legacy `start` entrypoint as a thin redirect to the common command.
- `skills/kp-issue-finish/SKILL.md` — preserve the configured legacy `finish` entrypoint as a thin redirect to the common command.
- `skills/kp-issue-rename/SKILL.md` — preserve the configured legacy `rename` entrypoint as a thin redirect to the common command.
- `tests/test_issue_skills.py` — assert invocation conventions, skill-loading guidance, compatibility redirects, confirmation shape across gates, finish aliases, unchanged routing/auto-approval, inventory parity, and no-marker detection behavior.

`skills/kp-issue/commands/start.md` has no confirmation gate; requests for a missing key or specification selection are input/clarification paths and remain outside the confirmation contract unless they are rewritten as confirmation decisions.

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|---|---|---|---|---|---|
| Skill invocation contract | Agent interface | Tell each agent how to load and invoke the shared skill | 1.1–1.3 | Existing agent skill mechanism (P0) | Markdown |
| Confirmation contract | Workflow instructions | Define question tool, option order, recommendation text, and Other | 2.1–2.4 | Agent `ask_user_question` tool (P0) | Markdown decision contract |
| Legacy compatibility contract | Agent interface | Keep configured command skill names as thin redirects to the common router | 1.4, 4.4 | Shared `kp-issue` skill (P0) | Markdown redirect contract |
| Finish argument contract | Workflow instructions | Map short aliases to the existing long arguments | 3.1–3.3 | Existing finish parser guidance (P0) | Markdown argument contract |
| Skill contract tests | Validation | Detect drift across invocation, compatibility, gates, aliases, and routing | 4.1–4.4 | Python unittest (P0) | Test assertions |

### Skill invocation contract
- **Responsibilities**: Name Codex `$kp-issue`, OpenCode `@kp-issue`, common `/kp-issue`, and Pi/omp `/skill:kp-issue` forms in agent-specific contexts; require using the agent's skill mechanism, never shell execution of a skill name.
- **Invariant**: The common router continues matching the same command tokens and forwarding the rest unchanged.

### Legacy compatibility contract
- **Responsibilities**: Provide the five configured `kp-issue-*` skill names as thin redirects to their shared `kp-issue` command; preserve each configured frontmatter contract; forward remaining input tokens unchanged; include no adapter or script copies.
- **Invariant**: Installing a legacy entrypoint does not change common command routing or require duplicate runtime assets.

### Confirmation contract
- **Responsibilities**: For each workflow confirmation, identify the agent's `ask_user_question` tool and require one multiple-choice question; put the recommended option first; start its description with `Recommended:` and explain why; include Other for a user-provided answer.
- **Invariant**: Other and unrecognized responses do not imply a state-changing decision. Existing finish auto-approval remains a documented no-prompt path when its required inputs are present.
- **Covered gates**: `new` draft and post-creation gates; `plan` discovery, unknown-context, requirements/design/tasks, and final start gates; interactive `finish` plan, knowledge, closure, and unsafe-state decisions; `rename` ambiguous-spec selection.

### Finish argument contract
- **Responsibilities**: Treat `-i` as equivalent to `--issue` and `-b` as equivalent to `--base`; preserve order-independent parsing and cancel behavior.
- **Invariant**: Alias values are not flags and `--cancel` does not require a base branch.

### Skill contract tests
- **Responsibilities**: Check exact invocation conventions; shell-command prohibition; gate prompt shape and policy; finish aliases; routing and auto-approval invariants.
- **Invariant**: Tests cover each confirmation gate and explicitly allow finish's auto-approval branch to have no prompt.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|---|---|---|---|---|
| 1.1 | Agent-specific invocation forms | Skill invocation contract | Metadata and Markdown | Entry |
| 1.2 | Use agent skill mechanism, not shell | Skill invocation contract | Markdown | Entry |
| 1.3 | Preserve token routing | Skill invocation contract, skill contract tests | Dispatcher contract | Entry |
| 1.4 | Preserve configured legacy command entrypoints | Legacy compatibility contract | Thin skill redirects | Legacy entry |
| 2.1 | Use `ask_user_question` for confirmations | Confirmation contract | Agent tool | Confirmation gates |
| 2.2 | Multiple-choice, recommended first with rationale | Confirmation contract | Choice description contract | Confirmation gates |
| 2.3 | Include Other | Confirmation contract | Choice contract | Confirmation gates |
| 2.4 | Preserve finish auto-approval | Confirmation contract, skill contract tests | `AUTO_YES` branches | Finish |
| 3.1 | Add `-i` alias | Finish argument contract, skill contract tests | Argument contract | Finish parsing |
| 3.2 | Add `-b` alias | Finish argument contract, skill contract tests | Argument contract | Finish parsing |
| 3.3 | Preserve order and cancel semantics | Finish argument contract, skill contract tests | Argument contract | Finish parsing |
| 4.1 | Check invocation guidance | Skill contract tests | Markdown assertions | Validation |
| 4.2 | Check all confirmation gates | Skill contract tests | Markdown assertions | Validation |
| 4.3 | Check aliases and routing | Skill contract tests | Markdown assertions | Validation |
| 4.4 | Check compatibility and inventory parity | Legacy compatibility contract, skill contract tests | Redirects and dependency inventory | Validation |

## Testing Strategy

Use the existing `tests/test_issue_skills.py` contract suite. Add or update focused assertions to cover:
- Each required invocation form and explicit no-shell skill loading.
- Every confirmation gate's tool, multiple-choice shape, recommended-first order, `Recommended:` reason, and Other option.
- Explicitly non-confirmation input collection separately from confirmation gates.
- Both finish aliases, values in supported orderings, and `--cancel` base omission.
- Existing dispatcher token forwarding and finish auto-approval behavior.
- All five configured legacy redirects and dependency inventory parity.
- The no-marker fixture removes Tern and Herdr Desktop detection variables from the child environment, then verifies the documented `unknown`/`DETECT_FAILED` result; production detection remains unchanged.
