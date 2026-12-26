# Design Document

## Overview
This feature makes the existing `kp-issue` skill contract clear across supported agents. Users and agents will see each supported invocation form, five legacy command names will be disabled and removed from the repository, confirmation gates will specify a consistent question shape, and `finish` will document short aliases for issue and base arguments.

The implementation updates skill documents, local configuration, dependency inventory, and repository contract tests. It marks five legacy names uninstalled and removes their local directories. The no-marker host-detection test remains deterministic and asserts the documented `unknown`/`DETECT_FAILED` result; production runtime behavior stays unchanged.

### Goals
- Document the supported agent-specific invocation forms and skill-loading rule.
- Mark the five legacy command skill names uninstalled and remove their local skill directories.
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
- The five legacy names set to uninstalled in `config.yaml`, with no corresponding local skill directories.
- Confirmation instructions in existing command workflows.
- Finish short-alias documentation and parsing guidance.
- Contract tests for these instructions, aliases, legacy redirects, and deterministic no-marker host-detection behavior.

### Out of Boundary
- Host adapter implementation, Kanpal APIs, and runtime behavior.
- Implementation of issue work after the approved specification handoff.
- Changes to finish auto-approval semantics already covered by ASK-39.

### Allowed Dependencies
- Existing `kp-issue` dispatcher and command workflows.
- The five legacy skill names in `config.yaml`, their uninstalled state, and the assertion that their local directories are absent.
- The existing skill-dependency inventory, updated to 11 local skills.
- Each supported agent's `ask_user_question` tool and skill-loading mechanism.
- Existing test helpers and `tests/test_issue_skills.py`.

### Revalidation Triggers
- A change to supported agent invocation syntax.
- A new confirmation gate or a change to recognized decision outcomes.
- A change to finish argument parsing, cancellation, or `AUTO_YES` behavior.
- A new command file or a change to dispatcher routing.

## Architecture

### Existing Architecture Analysis
The skill entrypoint routes the command token to one existing command document and passes all remaining tokens unchanged. Before this change, `config.yaml` marked five legacy command-skill names installed, local redirect directories existed, and `docs/skill-dependencies.md` counted them in a 16-skill inventory. The user directed that those names be uninstalled and their directories removed. `tests/test_issue_skills.py` also exercises the host-runtime shell adapter; its no-marker detection test inherits a Tern environment from the shared fixture and must isolate the child environment before checking the documented `unknown`/`DETECT_FAILED` result.

### Architecture Pattern & Boundary Map
- **Selected pattern**: Update existing instruction contracts, explicitly uninstall legacy command names, remove their local directories, and keep contract tests deterministic.
- **Responsibility boundary**: The shared skill defines user-facing invocation; the five old names are uninstalled and absent; command Markdown defines confirmations and finish aliases; the Python test file checks these contracts and controls its own runtime-test environment.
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
- `config.yaml` — mark the five legacy command names uninstalled so `skill-manager-cli` removes their managed links.
- `docs/skill-dependencies.md` — remove the five legacy skill rows and per-skill sections; update the installed skill inventory and consolidate command dependencies under `kp-issue`.
- `tests/test_issue_skills.py` — assert invocation conventions, skill-loading guidance, legacy uninstalled state/absence, confirmation shape across gates, finish aliases, unchanged routing/auto-approval, and inventory parity.
- `tests/test_host_runtime.py` — scan only existing local skill documents for removed host functions, so uninstalled directories are not opened.

`skills/kp-issue/commands/start.md` has no confirmation gate; requests for a missing key or specification selection are input/clarification paths and remain outside the confirmation contract unless they are rewritten as confirmation decisions.

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|---|---|---|---|---|---|
| Skill invocation contract | Agent interface | Tell each agent how to load and invoke the shared skill | 1.1–1.3 | Existing agent skill mechanism (P0) | Markdown |
| Confirmation contract | Workflow instructions | Define question tool, option order, recommendation text, and Other | 2.1–2.4 | Agent `ask_user_question` tool (P0) | Markdown decision contract |
| Legacy removal contract | Configuration | Mark the five command names uninstalled and exclude their local directories | 1.4, 4.4 | `config.yaml` and local inventory (P0) | Config and directory-state contract |
| Finish argument contract | Workflow instructions | Map short aliases to the existing long arguments | 3.1–3.3 | Existing finish parser guidance (P0) | Markdown argument contract |
| Skill contract tests | Validation | Detect drift across invocation, uninstall state, gates, aliases, and routing | 4.1–4.4 | Python unittest (P0) | Test assertions |

### Skill invocation contract
- **Responsibilities**: Name Codex `$kp-issue`, OpenCode `@kp-issue`, common `/kp-issue`, and Pi/omp `/skill:kp-issue` forms in agent-specific contexts; require using the agent's skill mechanism, never shell execution of a skill name.
- **Invariant**: The common router continues matching the same command tokens and forwarding the rest unchanged.

### Legacy removal contract
- **Responsibilities**: Keep the five command names in `config.yaml` with `state: uninstalled`; remove their local directories and exclude them from the dependency inventory.
- **Invariant**: The unified `kp-issue` entrypoint and its command routing remain the only local interface for these workflows.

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
| 1.4 | Uninstall legacy command names and remove local directories | Legacy removal contract | Config and local directory inventory | Installer state |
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
| 4.4 | Check legacy uninstall state and inventory parity | Legacy removal contract, skill contract tests | Config and dependency inventory | Validation |

## Testing Strategy

Use the existing `tests/test_issue_skills.py` contract suite and `tests/test_host_runtime.py` host-boundary checks. Add or update focused assertions to cover:
- Each required invocation form and explicit no-shell skill loading.
- Every confirmation gate's tool, multiple-choice shape, recommended-first order, `Recommended:` reason, and Other option.
- Explicitly non-confirmation input collection separately from confirmation gates.
- Both finish aliases, values in supported orderings, and `--cancel` base omission.
- Existing dispatcher token forwarding and finish auto-approval behavior.
- All five legacy names are uninstalled, their directories are absent, and the dependency inventory matches the 11 local skills.
- Host-runtime static scans inspect each existing local `SKILL.md` without opening uninstalled paths.
- The no-marker fixture removes Tern and Herdr Desktop detection variables from the child environment, then verifies the documented `unknown`/`DETECT_FAILED` result; production detection remains unchanged.
