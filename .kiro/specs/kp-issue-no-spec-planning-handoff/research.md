## Summary
- **Feature**: `kp-issue-no-spec-planning-handoff`
- **Discovery Scope**: Extension
- **Key Findings**:
  - The existing Path B handoff is defined in `skills/kp-issue/commands/plan.md`; it currently reports direct implementation and explicitly does not ask or invoke `kp-issue start`.
  - `skills/kp-issue/commands/start.md` already supports the no-spec command `/kp-issue start <issue-key> --no-spec`.
  - `tests/test_issue_skills.py` contains a contract assertion that currently requires Path B not to ask; the new behavior needs that assertion revised while preserving the spec-backed checks.
  - No new libraries, external APIs, or runtime components are required.

## Research Log

### Existing workflow and downstream command
- **Context**: Determine whether the requested opt-in can use an existing start contract.
- **Sources Consulted**: `skills/kp-issue/commands/plan.md`; `skills/kp-issue/commands/start.md`; `tests/test_issue_skills.py`.
- **Findings**: The start workflow accepts `--no-spec`, and its managed-launch forms preserve the flag. Planning has separate Path B and spec-backed behavior. Current tests assert that Path B does not ask to invoke start.
- **Implications**: Extend only the Path B terminal decision in the planner and revise the tests around that explicit contract. Keep the no-spec flag and the spec-backed flow unchanged.

### Repository alignment
- **Context**: Identify copy and validation conventions for workflow changes.
- **Sources Consulted**: `.kiro/steering/tech.md`; `.kiro/steering/structure.md`; `config.yaml`; `tests/test_issue_skills.py`.
- **Findings**: Skills are self-contained Markdown packages; `config.yaml` is canonical for managed installation state; Python unit tests assert workflow contracts and inventory parity. Repository instructions keep skill changes within repository-owned skill paths and configuration.
- **Implications**: Update the canonical workflow and focused contract assertions, synchronizing repository-owned mirrors if any. Do not edit global installed skill directories. No runtime adapter or dependency changes are needed.

### Repository-owned workflow visualization
- **Context**: Task 5.2's mirror inventory found a tracked Mermaid overview that still says Path B must not invoke `start`.
- **Sources Consulted**: `docs/skills/kp-issue/workflow.md`; `skills/kp-issue/commands/plan.md`; repository `AGENTS.md`; requirements 1.2 and 3.3.
- **Findings**: The overview is a repository-owned workflow visualization, not a second command file, but its Path B outcome contradicts the approved post-`todo` Yes/No/Other choice. No global installed copy is in scope.
- **Implications**: Add the overview to the design's file plan and synchronize it with the canonical planner; assert the decision and explicit-Yes-only invocation in repository tests.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Extend Path B branch | Add a structured start choice after verified `todo` status | Small, reuses existing start and question contracts | Must preserve safe behavior for all non-Yes outcomes | Selected; smallest change that fulfills ASK-65 |
| Add a new handoff component | Separate Path B decision into a helper or new workflow | Could isolate decision logic | Adds a boundary and synchronization burden for one branch | Rejected as unnecessary for a documentation-defined workflow |

## Design Decisions

### Decision: Ask before starting no-spec implementation
- **Context**: ASK-65 requires an explicit user choice after no-spec planning completes.
- **Alternatives Considered**:
  1. Keep the existing report-only direct handoff.
  2. Ask whether to start and invoke only after explicit Yes.
- **Selected Approach**: Ask after verifying the issue in `todo`; invoke `/kp-issue start <issue-key> --no-spec` only for an explicit Yes.
- **Rationale**: This preserves the existing no-spec start contract while implementing the requested opt-in behavior.
- **Trade-offs**: Adds a decision interaction to Path B; every other response must continue to avoid invocation.
- **Follow-up**: Verify the command is only reachable from the explicit Yes result and the spec-backed prompt remains unchanged.

### Decision: Keep the change inside the existing planning workflow
- **Context**: The change is one additional terminal decision in an existing branch.
- **Alternatives Considered**:
  1. Add a new runtime component or adapter operation.
  2. Extend the workflow text and its existing contract assertions.
- **Selected Approach**: Extend the existing workflow and its repository tests.
- **Rationale**: The project implements these flows as self-contained skill instructions with contract tests; no new runtime capability is needed.
- **Trade-offs**: Copy synchronization remains a maintenance responsibility.
- **Follow-up**: Check repository-owned workflow mirrors against the canonical workflow during implementation; keep global installations out of the change.

## Risks & Mitigations
- A non-Yes response could accidentally trigger implementation — define invocation only under explicit Yes and assert all other outcomes do not invoke.
- The issue could be reported complete before reaching `todo` — require fresh state verification before asking.
- The existing spec-backed prompt could be changed inadvertently — preserve and assert that route separately.

## References
- Repository files consulted: `skills/kp-issue/commands/plan.md`, `skills/kp-issue/commands/start.md`, `docs/skills/kp-issue/workflow.md`, `tests/test_issue_skills.py`, `config.yaml`, `.kiro/steering/tech.md`, `.kiro/steering/structure.md`.
