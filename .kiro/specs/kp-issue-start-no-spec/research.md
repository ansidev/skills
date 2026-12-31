## Summary
- **Feature**: `kp-issue-start-no-spec`
- **Discovery Scope**: Extension
- **Key Findings**:
  - `skills/kp-issue/commands/start.md` owns issue lifecycle and implementation handoff; its current spec gate is explicit and must remain the default.
  - The shared dispatcher forwards command tokens unchanged, so `start.md` owns parsing the one issue key and optional `--no-spec` flag.
  - The repo already has focused issue-skill contract checks in `tests/test_issue_skills.py` and a workflow summary in `docs/skills/kp-issue/workflow.md`.
  - `/goal` availability is provider-specific. `tmonk/pi-goal-x` is evidenced for Pi; other agents need a compatible provider. Superpowers TDD and verification skills are not automatically loaded by `/goal`.

## Research Log

### Existing start workflow and extension point
- **Context**: Requirements add a direct implementation path while preserving existing behavior.
- **Sources Consulted**: `skills/kp-issue/commands/start.md`; `skills/kp-issue/SKILL.md`; `tests/test_issue_skills.py`; `docs/skills/kp-issue/workflow.md`.
- **Findings**:
  - `start.md` handles Kanpal lookup, assignment, issue-worktree and runtime gates, spec approval, implementation, validation, commit, and `in-review` completion.
  - The default spec handoff is in start step 8; it requires an unambiguous spec and all three approval flags before `/kiro-impl`.
  - The dispatcher maps `start` to `commands/start.md` and preserves remaining tokens unchanged.
  - `tests/test_issue_skills.py` checks the start contract and its runtime gates; another test covers dispatcher routing. The workflow summary documents the current default path.
- **Implications**: Parse mode in `start.md`, retain all earlier gates, and branch only at the spec/implementation handoff. Update the focused contract test and workflow summary with the new invocation and both handoffs.

### Provider and skill availability
- **Context**: Direct mode needs `/goal` and must state TDD and verification obligations accurately.
- **Sources Consulted**: ASK-61 description; `docs/skill-dependencies.md`; [pi-goal-x README](https://github.com/tmonk/pi-goal-x/blob/main/README.md); [Superpowers repository](https://github.com/obra/superpowers).
- **Findings**:
  - The Superpowers repository provides the named TDD and verification skills, but `pi-goal-x` documentation does not establish automatic loading of those skills.
  - `pi-goal-x` is a Pi extension. Its documentation does not establish support for other coding agents.
  - Both projects identify MIT licensing; no license incompatibility was found.
- **Implications**: Include TDD and verification in the `/goal` instructions themselves. Document Superpowers skills as dependencies to use where available. State Pi/oh-my-pi provider guidance and require compatible `/goal` support for other agents; do not imply provider portability.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|-------|-------------|------------|---------------------|-------|
| Extend existing start workflow | Add optional mode parsing and branch at the existing implementation handoff | One entrypoint; shares lifecycle and worktree gates; minimal files | `start.md` gains a second handoff path | Selected; aligns with ASK-61 and the established command contract |
| Separate direct command | Add another command or workflow for spec-free implementation | Isolates the direct handoff | Duplicates lookup, assignment, runtime, and completion guidance; deviates from requested `start --no-spec` interface | Rejected for this scope |
| Hybrid dispatch | Keep `start` parsing but move direct mode to a new workflow file | Could isolate text if the branch grows | Adds a new internal contract/file without present complexity requiring it | Not needed unless implementation evidence shows `start.md` cannot own the small branch clearly |

## Design Decisions

### Decision: Keep direct mode inside `start`
- **Context**: ASK-61 requests an optional mode on the existing command and requires existing default behavior.
- **Alternatives Considered**:
  1. Add a separate direct implementation command.
  2. Add a second workflow file and delegate to it from `start`.
- **Selected Approach**: Parse one issue key and optional `--no-spec` in either order, then branch after shared issue/worktree/runtime preconditions.
- **Rationale**: The existing workflow already owns those preconditions and the implementation handoff; a single opt-in branch avoids duplicated lifecycle contracts.
- **Trade-offs**: The existing workflow becomes longer, but remains the sole owner of start behavior and can be covered by the current focused contract test.
- **Follow-up**: Verify the default path still requires all three approvals and the direct path invokes `/goal` first.

### Decision: State provider and skill obligations explicitly
- **Context**: `/goal` provider and Superpowers skill availability differ by agent.
- **Alternatives Considered**:
  1. Assume `/goal` loads TDD and verification skills and is portable to all agents.
  2. State the obligations in `/goal` instructions and document provider requirements per agent.
- **Selected Approach**: Use the second option.
- **Rationale**: It matches the upstream evidence and avoids overstating provider capabilities.
- **Trade-offs**: Non-Pi agents must arrange a compatible provider before using direct mode.
- **Follow-up**: Make the unavailable-provider stop condition actionable and document dependencies in the repository's existing dependency guide format.

## Risks & Mitigations
- A parser change could weaken the spec-backed gate — keep mode selection explicit and cover both paths in contract checks.
- A `/goal` provider may be missing — stop before direct implementation with a clear provider requirement.
- Evidence reporting could become vague — require measured values/results plus a pointer to the recorded evidence.
- The repository has no `.kiro/steering/` context files — design relies on the existing skill workflow, contract tests, and docs conventions recorded above.

## References
- [pi-goal-x README](https://github.com/tmonk/pi-goal-x/blob/main/README.md) — Pi `/goal` provider behavior and extension guidance.
- [Superpowers](https://github.com/obra/superpowers) — named TDD and verification skills.
- `skills/kp-issue/commands/start.md` — current start workflow and gates.
- `tests/test_issue_skills.py` — start and dispatcher contract checks.
- `docs/skill-dependencies.md` — dependency guidance conventions.
- `docs/skills/kp-issue/workflow.md` — summarized issue workflow.
