# Research & Design Decisions

## Summary
- **Feature**: `kp-issue-agent-portability`
- **Discovery Scope**: Extension
- **Key Findings**:
  - The skill has one shared dispatcher and five command workflows; command invocations currently use slash syntax as if universal.
  - `config.yaml` marks five legacy command skills installed, the dependency guide lists them, and existing contract tests require thin redirects; their files are missing from the current checkout.
  - The no-marker detection test reuses a fixture that sets `TERM_PROGRAM=tern`; after clearing those child-environment markers, the documented adapter result is `unknown` with `DETECT_FAILED`, not `outside`.

## Research Log

### Existing skill and test contracts
- **Context**: Determine which existing files carry the behavior and where contract checks should live.
- **Sources Consulted**: `skills/kp-issue/SKILL.md`; `skills/kp-issue/commands/{new,plan,start,finish,rename}.md`; `tests/test_issue_skills.py`; `docs/specs/ASK-29/requirements.md`; completed `docs/specs/ask-39-finish-auto-approval/`.
- **Findings**: The dispatcher preserves the command and remaining input tokens. `config.yaml` lists five legacy command skill names as installed, while `docs/skill-dependencies.md` and existing tests expect all 16 local skill directories. The current checkout has only 11 skill directories, and the five missing `kp-issue-*` redirects account for the inventory gap. The no-marker detection test inherits Tern variables from its shared fixture; the canonical runtime contract returns `unknown` with `DETECT_FAILED` when no supported marker is present. Confirmation flows are spread across `new`, `plan`, and `finish`; the `new` post-creation gate and its test currently prohibit Other, which conflicts with ASK-42. `start` has no confirmation gate.
- **Implications**: Restore the five thin compatibility redirects, isolate the no-marker test by removing host-detection variables from its subprocess environment, assert the documented `unknown`/`DETECT_FAILED` outcome, and keep production host detection unchanged. Use one confirmation contract and preserve finish auto-approval.

### Portability and dependency assessment
- **Context**: Check whether this work introduces technology, runtime, licensing, or external integration constraints.
- **Sources Consulted**: Repository skill metadata, command documents, contract tests, and an independent viability review.
- **Findings**: The change is limited to skill Markdown and Python contract assertions/test setup. It adds no library, production runtime operation, service integration, or license dependency. Existing repository configuration and tests establish the legacy redirects as required compatibility files.
- **Implications**: No external technology research or new dependency is needed. Restore only the missing redirect documents and make the test fixture deterministic.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|---|---|---|---|---|
| Add a separate prompt abstraction | Define a generalized confirmation framework outside the skill documents | Could centralize policy | Adds a new mechanism and duplicates the existing instruction-driven workflow | Rejected: no runtime or abstraction is needed |
| Update existing skill contracts and tests | State portable invocation and question rules in the existing files; test the written contract | Fits repository conventions and preserves the dispatcher | Markdown contracts need focused assertions to prevent drift | Selected |

## Design Decisions

### Decision: Keep portability in the existing skill and test boundary
- **Context**: All requirements concern how existing commands are invoked, described, and verified.
- **Alternatives Considered**:
  1. Add a shared runtime question helper or new command layer.
  2. Update the existing skill metadata, command instructions, and tests.
- **Selected Approach**: Update the existing `kp-issue` Markdown contract, restore the five config-listed thin redirects, and update `tests/test_issue_skills.py` without adding runtime code.
- **Rationale**: The repository config and dependency inventory already declare these entrypoints, and tests enforce their redirect contract.
- **Trade-offs**: Consistency is enforced by documentation and tests, so future command aliases must remain in the shared contract check.
- **Follow-up**: Verify all confirmation gates, including the ASK-29 post-creation gate, are represented in assertions.

### Decision: Preserve finish auto-approval while requiring Other on interactive confirmations
- **Context**: ASK-42 requires Other on every confirmation; ASK-39 preserves `AUTO_YES` prompt-skipping and pre-approval records.
- **Alternatives Considered**:
  1. Keep the old exact two-choice `new` gate and exempt it from Other.
  2. Apply the ASK-42 confirmation contract to the `new` gate and update its test, while retaining finish auto-approval branches.
- **Selected Approach**: Apply Other and the recommended-option shape to every confirmation gate. Preserve finish's no-prompt auto path when the required inputs and `AUTO_YES` state permit it.
- **Rationale**: This meets ASK-42 without changing the separate finish behavior approved in ASK-39.
- **Trade-offs**: The ASK-29 two-choice restriction is superseded for the one post-creation gate; the existing contract test must change with it.
- **Follow-up**: Confirm non-consent outcomes, including Other responses, do not silently authorize planning or issue changes.

## Risks & Mitigations
- **Risk**: A test may assert that a gate has no Other option. **Mitigation**: Update the exact `new` exit-gate assertion and add coverage for the shared question contract.
- **Risk**: An Other response may be mistaken for approval. **Mitigation**: Keep state-changing actions gated on an explicit recognized option; treat any other answer as user input or a stop according to the command flow.
