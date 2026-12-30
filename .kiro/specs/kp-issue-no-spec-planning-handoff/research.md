# Research & Design Decisions

## Summary
- **Feature**: `kp-issue-no-spec-planning-handoff`
- **Discovery Scope**: Extension
- **Key Findings**:
  - `kiro-discovery` Path B explicitly recommends direct implementation and stops before writing spec files.
  - `kp-issue start` requires a spec with approved requirements, design, and tasks, so it cannot serve as the handoff for Path B.
  - The plan workflow currently transitions to `todo` only after spec approvals and always offers the start prompt after that transition.
  - The local skill inventory contains 14 directories, while the dependency document and its assertions still described 11; three directories were missing from the matrix and reference.

## Research Log

### Planning workflow integration and handoff
- **Context**: An explicit discovery Path B currently has no completion path in `kp-issue plan`.
- **Sources Consulted**: `skills/kp-issue/commands/plan.md`; `skills/kp-issue/commands/start.md`; `tests/test_issue_skills.py`; `skills/kiro-discovery/SKILL.md`; the existing `.kiro/specs/issue-planning-recursion/requirements.md`.
- **Findings**:
  - `plan.md` requires approved requirements, design, tasks, and corresponding spec metadata before status advancement.
  - `start.md` stops when no matching approved specification exists.
  - Existing plan assertions cover question gates, launch safety, and status preservation, but do not establish a Path B handoff result.
  - The repository workflow and installed `.agents` workflow are byte-identical; the Pi skill path resolves to the `.agents` copy.
- **Implications**: Implement Path B as a distinct terminal handoff in `plan.md`; keep the current spec-backed route intact; add assertions that define both outcomes. Keep installed workflow copies synchronized with the repository source.

### Local skill inventory documentation parity
- **Context**: The canonical test suite exposed two existing failures: the dependency document inventory did not match the repository's local skill directories, and a test still hard-coded the old count of 11.
- **Sources Consulted**: `skills/` directory inventory; `config.yaml` local repository block; `docs/skill-dependencies.md`; `tests/test_issue_skills.py`; the `design-principles`, `empirical-research`, and `project-goals` skill files.
- **Findings**:
  - There are 14 local skill directories; `design-principles`, `empirical-research`, and `project-goals` were absent from the document.
  - Seven skills are explicitly `installed`, four are explicitly `uninstalled`, and the three new directories are not listed in the local config block.
  - `empirical-research` depends on `design-principles`, `project-goals`, and accessible installed repository guidance.
- **Implications**: Update only the dependency documentation and its parity/count assertions. Preserve `config.yaml` installation state and distinguish unconfigured entries from explicit `uninstalled` entries.

### Host and dependency compatibility
- **Context**: The planning addition must fit the current issue workflow and runtime handling.
- **Sources Consulted**: `skills/kp-issue/commands/plan.md`; vendored host runtime adapter; repository test contract.
- **Findings**:
  - The new branch is reached after verified worktree context and current issue revalidation, so it does not need a new host integration or dependency.
  - A failed, missing, or ambiguous discovery result cannot safely establish Path B.
  - The chosen `todo` direct handoff must skip the existing start question because `start.md` requires an approved spec.
- **Implications**: Reuse existing Kanpal assignment and status operations; make the discovery-result check explicit; report failures without claiming completion.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Explicit Path B handoff | Add a no-spec completion branch to the plan workflow | Small, keeps discovery and start contracts intact | Requires a clear terminal result and separate status checks | Selected |
| Spec-free start support | Expand start to implement work without an approved spec | One command sequence for all issue types | Broadens start and implementation scope; removes a meaningful spec boundary | Rejected as out of scope |
| Leave issue in backlog | Report direct implementation without changing status | Avoids status policy changes | Does not complete the requested planning handoff | Rejected by user |

## Design Decisions

### Decision: Make Path B a separate terminal handoff
- **Context**: Discovery's no-spec result cannot satisfy the existing spec approval gate, and `kp-issue start` requires an approved spec.
- **Alternatives Considered**:
  1. Move Path B issues to `todo` and invoke or offer `kp-issue start`.
  2. Leave Path B issues in `backlog` and recommend direct implementation.
  3. Move Path B issues to `todo`, report a direct implementation handoff, and omit the start prompt.
- **Selected Approach**: Option 3, as explicitly selected by the user.
- **Rationale**: It completes planning while keeping the start command's approved-spec contract intact.
- **Trade-offs**: `todo` carries a direct-handoff interpretation for Path B and must be clearly reported; the issue is not immediately actionable through `kp-issue start`.
- **Follow-up**: Ensure tests distinguish the no-spec result from a missing or failed discovery result and verify the spec-backed final prompt remains.

### Decision: Preserve one canonical workflow source
- **Context**: The workflow exists in the repository and as an installed `.agents` copy; the Pi path is linked to the installed copy.
- **Alternatives Considered**:
  1. Edit the repository source only and leave an installed copy stale.
  2. Keep the repository and installed workflow copies synchronized and retain the repository assertions as the portable regression contract.
- **Selected Approach**: Option 2.
- **Rationale**: It satisfies the issue's copy-consistency criterion without making tests depend on a specific developer home directory.
- **Trade-offs**: The implementation must verify the installed copy after applying the repository skill state.
- **Follow-up**: Compare the installed and repository workflow files after synchronization.

### Decision: Keep dependency inventory parity as repository maintenance
- **Context**: The full test suite fails on dependency documentation drift unrelated to Path B, and the user approved fixing that baseline drift to complete validation.
- **Alternatives Considered**:
  1. Leave the suite red and stop before review/commit.
  2. Update the dependency inventory documentation and its parity/count assertions without changing installation state.
- **Selected Approach**: Option 2.
- **Rationale**: It makes the inventory accurate to the current repository and allows the canonical suite to verify the issue change.
- **Trade-offs**: Adds a small documentation/test maintenance scope to the issue.
- **Follow-up**: Re-run inventory parity checks and the full suite.

## Risks & Mitigations
- Risk: A vague discovery output is mistaken for Path B — Mitigation: require an explicit no-spec-needed result and preserve stop behavior for missing, failed, or ambiguous output.
- Risk: The no-spec path is accidentally offered to `kp-issue start` — Mitigation: make the handoff a distinct terminal result and assert that only spec-backed completion offers the start prompt.
- Risk: A workflow copy becomes stale — Mitigation: preserve repository assertions and verify the installed copy matches the repository workflow.

## References
- `skills/kiro-discovery/SKILL.md` — Path B definition and recommendation.
- `skills/kp-issue/commands/plan.md` — current planning and approval flow.
- `skills/kp-issue/commands/start.md` — approved-spec prerequisite.
- `tests/test_issue_skills.py` — workflow contract assertions.
- `.kiro/specs/issue-planning-recursion/requirements.md` — adjacent planning safety contract.
