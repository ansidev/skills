# Research & Design Decisions

## Summary
- **Feature**: `kp-issue-finish-delegation`
- **Discovery Scope**: Extension
- **Key Findings**:
  - `skills/kp-issue/commands/finish.md` is the canonical behavior contract; no executable finish parser or service is involved.
  - The current Rebase step documents four agent-specific invocation forms and categorically says not to run the skill as a shell command, but does not say to follow its already-loaded procedure when a distinct skill-call tool is unavailable.
  - `tests/test_issue_skills.py` already contains a focused test for the rebase invocation contract and is the established location for workflow contract checks.

## Research Log

### Finish delegation and test extension point
- **Context**: Identify the smallest existing integration point for ASK-68 and check adjacent spec overlap.
- **Sources Consulted**: `skills/kp-issue/commands/finish.md`; `tests/test_issue_skills.py`; `.kiro/specs/kp-issue-agent-portability/requirements.md`; `.kiro/steering/{product,tech,structure}.md`.
- **Findings**: Finish already requires the `wt-rebase` procedure, preserves issue status on failure, and requires reporting worktree state. The portability spec covers invocation syntax and shell prohibition, but not false-stop handling. The test file has `test_kp_issue_finish_rebase_uses_supported_skill_invocations` for the current contract.
- **Implications**: Extend the finish delegation instructions and the existing focused contract-test area. Do not modify `wt-rebase` or general invocation conventions.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Finish-only contract clarification | Add an explicit fallback for executable loaded instructions and a precise genuine-blocker rule in the canonical finish workflow; extend existing contract checks | Smallest change; stays at the behavior owner; no runtime or dependency changes | Depends on agents reading the already-loaded procedure faithfully | Selected; aligns with documentation-driven architecture |
| Add a host skill-execution adapter | Create a runtime tool to invoke nested skills uniformly | Could standardize invocation across hosts | Adds host integration scope and duplicates existing agent mechanisms; unsupported by evidence in this issue | Rejected as unnecessary |

## Design Decisions

### Decision: Keep fallback in the finish workflow
- **Context**: A false stop occurred because the agent treated missing invocation tooling as missing execution capability.
- **Alternatives Considered**:
  1. Add a new host adapter for nested-skill execution.
  2. Clarify the current finish workflow to follow the loaded `wt-rebase` procedure through the session's supported path.
- **Selected Approach**: Update the canonical finish workflow's Rebase step and its focused contract checks.
- **Rationale**: Existing architecture is documentation-driven, and the demonstrated failure is an instruction-resolution error. No runtime integration change is needed to follow already-loaded instructions.
- **Trade-offs**: Agents remain responsible for applying the loaded procedure accurately; explicit blocker reporting makes any real limitation actionable.
- **Follow-up**: Ensure contract checks distinguish a missing distinct skill-call tool from a genuinely unavailable operation path.

## Risks & Mitigations
- Risk: Agents may read the fallback as permission to bypass `wt-rebase` safety rules. Mitigation: State that the loaded procedure and all its constraints remain authoritative.
- Risk: The blocker fallback could be interpreted as permission to skip required rebase. Mitigation: Keep rebase mandatory and issue status unchanged on genuine failure.

## References
- `skills/kp-issue/commands/finish.md` — canonical finish workflow.
- `tests/test_issue_skills.py` — existing finish workflow contract checks.
- `.kiro/specs/kp-issue-agent-portability/requirements.md` — adjacent invocation guidance boundary.
