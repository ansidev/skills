# Research & Design Decisions

## Summary
- **Feature**: `kp-issue-no-spec-planning-handoff`
- **Discovery Scope**: Extension of the existing planning workflow.
- **Key Findings**:
  - `kiro-discovery` Path B explicitly recommends direct implementation and does not create a specification.
  - ASK-61 is marked done and defines `/kp-issue start <issue-key> --no-spec`; the default start path still requires approved requirements, design, and tasks.
  - The inspected ASK-54 worktree does not yet contain the ASK-61 mode in `skills/kp-issue/commands/start.md`, so the implementation baseline must make that dependency available before the command is treated as supported.
  - The plan workflow and its assertions already distinguish explicit Path B from spec-backed planning and uncertain discovery.
  - The local skill inventory contains 14 directories; the dependency document and assertions cover that inventory and configured states.

## Research Log

### Planning workflow and ASK-61 handoff
- **Context**: ASK-54 completes Path B planning, while ASK-61 adds a supported spec-free implementation entry point.
- **Sources Consulted**: ASK-54 and ASK-61 Kanpal descriptions; `skills/kp-issue/commands/plan.md`; `skills/kp-issue/commands/start.md`; `tests/test_issue_skills.py`; `skills/kiro-discovery/SKILL.md`; `.kiro/specs/issue-planning-recursion/requirements.md`.
- **Findings**:
  - Path B must be selected only from an explicit no-spec-needed discovery result.
  - ASK-61's issue contract specifies `--no-spec`, requires the start workflow to invoke `/goal`, and preserves the default approved-spec mode.
  - The current ASK-54 checkout's start workflow does not show that mode despite ASK-61's `done` status.
  - The plan workflow can report the downstream command without owning or invoking implementation.
- **Implications**: Report `/kp-issue start <issue-key> --no-spec` as the direct handoff, but do not launch it automatically. Keep ASK-61 as an explicit integration dependency and fail integration if its contract is absent. Preserve the spec-backed start question.

### Local skill inventory documentation parity
- **Context**: Existing inventory assertions cover local skill directories and configured install states.
- **Sources Consulted**: `skills/` directory inventory; `config.yaml`; `docs/skill-dependencies.md`; `tests/test_issue_skills.py`.
- **Findings**:
  - There are 14 local skill directories.
  - The inventory distinguishes configured installed/uninstalled skills from directories not listed in the local config block.
- **Implications**: Preserve the existing inventory correction and parity assertions; do not change installation state.

### Host and dependency compatibility
- **Context**: Path B runs after worktree and issue-state validation.
- **Sources Consulted**: `skills/kp-issue/commands/plan.md`; vendored host-runtime adapter; ASK-61 issue description; repository workflow assertions.
- **Findings**:
  - The no-spec branch needs no new host operation or runtime dependency.
  - Missing, failed, or ambiguous discovery cannot establish Path B.
  - The downstream `--no-spec` command belongs to ASK-61's start behavior and must be available in the implementation baseline.
- **Implications**: Reuse current Kanpal assignment and status operations. Keep responsibility for start execution in ASK-61's workflow.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Explicit Path B handoff with ASK-61 command | Add a no-spec branch to plan and report the supported command | Small; preserves plan/start responsibility boundary | Requires ASK-61's mode to be present in the implementation baseline | Selected |
| Invoke spec-free start automatically | Start implementation immediately after planning | Fewer manual steps | Removes the user's explicit start decision and crosses the planning boundary | Rejected |
| Keep omitting a start command | Report a generic direct implementation result | No command dependency | Leaves users without the supported ASK-61 handoff | Rejected |

## Design Decisions

### Decision: Report the Path B command without invoking it
- **Context**: ASK-61 adds a supported `--no-spec` start mode, while planning remains a separate approval and handoff workflow.
- **Alternatives Considered**:
  1. Invoke `/kp-issue start <issue-key> --no-spec` automatically.
  2. Report the command as the next step and return control to the user.
  3. Continue to omit the command.
- **Selected Approach**: Option 2.
- **Rationale**: It makes the direct handoff actionable while preserving user control and keeping start execution inside ASK-61.
- **Trade-offs**: Users must invoke the command after planning.
- **Follow-up**: Keep the existing final start question for spec-backed issues; Path B reports its command and stops.

### Decision: Treat ASK-61 as an integration prerequisite
- **Context**: ASK-61 is marked done, but its `--no-spec` behavior is absent from the inspected ASK-54 worktree.
- **Selected Approach**: Consume the contract without reimplementing it; require the mode to be present in the implementation baseline.
- **Rationale**: Avoids duplicate ownership while preventing a handoff to a command that is unavailable.
- **Trade-offs**: ASK-54 implementation may need the completed ASK-61 change brought into its baseline first.

### Decision: Preserve one canonical workflow source
- **Context**: The workflow exists in the repository and as an installed `.agents` copy; the Pi path resolves to the installed copy.
- **Selected Approach**: Keep repository and installed workflow copies synchronized and assert the repository contract portably.
- **Rationale**: Avoids stale deployed workflow behavior without making tests depend on a developer home directory.

### Decision: Keep dependency inventory parity in scope
- **Context**: ASK-54 includes acceptance criteria requiring relevant assertions and skill inventory documentation to remain aligned.
- **Selected Approach**: Preserve the dependency document and parity assertion work from the approved spec.
- **Rationale**: This work is already included in the issue's approved task set and does not change `config.yaml` state.

## Risks & Mitigations
- Risk: A vague discovery output is mistaken for Path B — Mitigation: require an explicit no-spec-needed result and stop on absent, failed, or ambiguous output.
- Risk: The handoff names a command that is not available in the implementation baseline — Mitigation: verify ASK-61's mode is present before integration and report the dependency blocker if absent.
- Risk: Planning accidentally starts implementation — Mitigation: report the no-spec command without invoking it.
- Risk: A workflow copy becomes stale — Mitigation: preserve copy synchronization assertions and verify installed copies.

## References
- `skills/kiro-discovery/SKILL.md` — Path B definition and recommendation.
- ASK-61 Kanpal issue description — `--no-spec` start contract.
- `skills/kp-issue/commands/plan.md` — planning flow.
- `skills/kp-issue/commands/start.md` — start behavior currently visible in this checkout.
- `tests/test_issue_skills.py` — workflow contract assertions.
- `.kiro/specs/issue-planning-recursion/requirements.md` — adjacent planning safety contract.
