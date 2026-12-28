## Summary
- **Feature**: ask-39-finish-auto-approval
- **Discovery Scope**: Extension
- **Key Findings**:
  - The canonical finish workflow is an instruction file at `skills/kp-issue/commands/finish.md`; no executable finish parser or runtime component is introduced by this specification.
  - Contract coverage lives in `tests/test_issue_skills.py` and must distinguish auto-approval from the no-flag interactive path.
  - Existing `knowledge-recording-improvements` spec establishes the knowledge-review context; this issue narrows the behavior around explicit `--yes`/`-y` invocation.

## Research Log

### Finish workflow extension points
- **Context**: Determine whether auto-approval requires new application architecture or an update to the existing workflow contract.
- **Sources Consulted**: `skills/kp-issue/commands/finish.md`; `tests/test_issue_skills.py`; `docs/specs/knowledge-recording-improvements/requirements.md`; ASK-39 issue description.
- **Findings**: The behavior is documented in one canonical instruction file, while existing tests assert its contract. The issue explicitly names the sections and test methods to update. No new dependency, stored schema, or host operation is required.
- **Implications**: Modify the existing finish instruction and its contract tests. Keep the user-facing draft visible in auto mode and preserve safe-stop behavior.

### Compatibility and risk
- **Context**: Verify the feature boundary against existing finish safety rules.
- **Sources Consulted**: `skills/kp-issue/commands/finish.md` Rules 6 and 11, merge workflow steps 1, 5, and 8; ASK-39 requirements.
- **Findings**: Required inputs and unsafe git states must still request user input. Rule 6 prohibits forced operations absent explicit authorization. No-flag behavior must retain the knowledge review and separate closure prompt.
- **Implications**: `AUTO_YES` controls confirmation gates only; it cannot convert errors or unsafe states into authorized operations.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|---|---|---|---|---|
| Extend existing workflow | Add explicit auto and interactive branches to `finish.md`, update contract tests | Smallest change; preserves current entrypoint and evidence model | Instruction branches could drift unless tests cover both modes | Selected |
| Add an executable wrapper | Introduce a parser/runner to handle finish operations | Could make behavior mechanically executable | Expands scope and duplicates existing instruction-driven tool orchestration | Rejected; not required by the issue |

## Design Decisions

### Decision: Keep auto-approval in the existing finish workflow
- **Context**: The issue asks for corrected flag parsing and confirmation behavior in an existing skill, not a new runner.
- **Alternatives Considered**:
  1. Extend `finish.md` and its contract tests.
  2. Add a new executable workflow layer.
- **Selected Approach**: Extend the canonical Markdown workflow with explicit `AUTO_YES` branches and test the instruction contract.
- **Rationale**: The repository already represents this workflow as instructions; a new execution layer would add a second mechanism without a requirement.
- **Trade-offs**: Correctness remains dependent on clear instructions and contract coverage; no parser is available to enforce semantics at runtime.
- **Follow-up**: Verify both flag spellings, the no-prompt auto path, pre-approval record contents, and no-flag prompt behavior in the scoped unittest class.

### Decision: Auto-approval cannot bypass safety stops
- **Context**: Users need unattended confirmation handling while risky or failed operations remain explicit.
- **Alternatives Considered**:
  1. Treat `--yes` as authorization for every decision.
  2. Skip only the named confirmation gates and preserve unsafe-state prompts and Rule 6.
- **Selected Approach**: Skip plan, knowledge review, and closure prompts only after required inputs are present; preserve all safety stops and forbidden-operation limits.
- **Rationale**: This matches the issue acceptance criteria and keeps existing safety constraints intact.
- **Trade-offs**: Some auto runs can still pause for missing information or unsafe state.
- **Follow-up**: Ensure contract tests do not assert that `--yes` suppresses prompts unrelated to the three named confirmations.

## Risks & Mitigations
- A requirement may conflate missing-input questions with the phrase “no confirmation prompt”; preserve the explicit exception for missing or unsafe information in the workflow and tests.
- Pre-approval records could be written after the dependent action; specify and verify recording before knowledge write and status transition.

## References
- ASK-39 issue description and acceptance criteria in Kanpal.
- `skills/kp-issue/commands/finish.md` — canonical finish workflow and safety rules.
- `tests/test_issue_skills.py` — finish contract assertions.
- `docs/specs/knowledge-recording-improvements/requirements.md` — adjacent knowledge review requirements.
