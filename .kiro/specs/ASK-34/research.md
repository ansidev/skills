# Research & Design Decisions — ASK-34

## Summary

- **Feature**: Migrate `kp-issue-new` and `kp-issue-plan` workflows to
  `kp-issue new` and `kp-issue plan`.
- **Discovery Scope**: Extension (existing dispatcher and canonical command
  files staged by ASK-33).
- **Key Findings**:
  - `skills/kp-issue/commands/new.md` and `plan.md` are byte-identical to
    `skills/kp-issue-new/SKILL.md` and `skills/kp-issue-plan/SKILL.md` minus
    frontmatter; only reference syntax needs migration.
  - The dispatcher already binds `<skill-directory>` to the `kp-issue` skill
    directory and forwards tokens unchanged, so existing
    `<skill-directory>/lib/host-runtime` and
    `<skill-directory>/scripts/zx-import.sh` references resolve to
    `skills/kp-issue/` once loaded from `commands/*.md`.
  - Sibling issues own the remaining work: ASK-37 thins legacy skill dirs and
    removes their `lib/`/`scripts/`; ASK-38 updates config, docs, and contract
    tests; ASK-35/36 migrate `start`/`finish`/`rename`.

## Research Log

### Canonical command files vs legacy skills

- **Context**: Determine what remains for ASK-34 after ASK-33.
- **Sources Consulted**: `diff -u` of `skills/kp-issue-{new,plan}/SKILL.md`
  against `skills/kp-issue/commands/{new,plan}.md`; `skills/kp-issue/SKILL.md`.
- **Findings**: Bodies are identical except frontmatter. `new.md` lacks an
  explicit invocation line; `plan.md` still uses `/kp-issue-plan`,
  `'/skill:kp-issue-plan <issue-key>'`, and `kp-issue-start`.
- **Implications**: Edit the two command files in place; no copy or move is
  needed.

### Test fixtures touching moved workflows

- **Context**: Identify tests that read or execute the migrated workflows.
- **Sources Consulted**: `tests/test_issue_skills.py`,
  `tests/test_kp_issue_plan_zoxide.py`, `tests/test_host_runtime.py`.
- **Findings**:
  - `test_issue_skills.py` new tests read
    `skills/kp-issue-new/SKILL.md`; plan tests read
    `skills/kp-issue-plan/SKILL.md`; plan adapter tests call
    `runtime_result("kp-issue-plan", ...)`.
  - `test_kp_issue_plan_zoxide.py` hardcodes
    `skills/kp-issue-plan/scripts/zx-import.sh`.
  - `test_host_runtime.py` legacy-skill loops remain valid while legacy
    directories exist and are owned by ASK-35/37/38.
- **Implications**: Update only the new/plan tests in
  `test_issue_skills.py` and the zoxide script path; leave legacy-layout
  assertions for sibling issues.

### Dispatcher binding and asset paths

- **Context**: Verify how migrated command files should reference bundled
  assets.
- **Sources Consulted**: `skills/kp-issue/SKILL.md` routing steps 1–3.
- **Findings**: The dispatcher binds `<skill-directory>` to the directory
  containing `kp-issue/SKILL.md`, so `<skill-directory>/lib/host-runtime` and
  `<skill-directory>/scripts/zx-import.sh` resolve inside `skills/kp-issue/`.
- **Implications**: Keep the existing `<skill-directory>` path forms in the
  command files; tests verify the bundled files exist under `skills/kp-issue/`.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| A. In-place canonical migration | Edit staged `commands/new.md` and `commands/plan.md`; update named tests | Smallest diff, matches ASK-33 layout and ASK-37/38 split | Legacy dirs still hold duplicate bodies until ASK-37 | Chosen |
| B. Delete legacy dirs now | Remove `skills/kp-issue-{new,plan}/` | Removes duplication sooner | Breaks legacy entrypoints and ASK-37 contract | Rejected |
| C. Keep legacy skills canonical | Point command files back at legacy skills | No rename work | Contradicts issue goal and ASK-33 self-contained layout | Rejected |

## Design Decisions

### Decision: In-place migration of canonical command files

- **Context**: Requirements 1.1–1.4 and 2.1–2.4.
- **Selected Approach**: Edit `commands/new.md` and `commands/plan.md` in place
  with unified invocation, launcher, and handoff strings; preserve all other
  instruction content.
- **Rationale**: ASK-33 already staged the canonical files; a content rename
  minimizes risk and keeps behavior identical.
- **Trade-offs**: Legacy skill bodies remain until ASK-37 thins them.
- **Follow-up**: ASK-37/38 should not reintroduce legacy names.

### Decision: Keep `<skill-directory>` asset references

- **Context**: Requirements 3.1–3.3.
- **Selected Approach**: Retain `<skill-directory>/lib/host-runtime` and
  `<skill-directory>/scripts/zx-import.sh`; rely on the dispatcher binding to
  the `kp-issue` skill directory.
- **Rationale**: Consistent with sibling command files and the ASK-33 routing
  contract; no hardcoded installed paths.
- **Trade-offs**: Correctness depends on the dispatcher binding rule, which is
  already part of `skills/kp-issue/SKILL.md`.
- **Follow-up**: Tests assert the bundled assets exist and command files use
  the `<skill-directory>` form.

### Decision: Update only the named behavioral tests

- **Context**: Requirements 4.1–4.4 and sibling scope boundaries.
- **Selected Approach**: Point new/plan tests at canonical command files and
  `kp-issue` adapter/import assets; keep legacy-layout assertions untouched.
- **Rationale**: Matches ASK-34 scope and avoids conflicting with ASK-37/38
  changes.
- **Trade-offs**: The suite temporarily asserts both legacy dirs and new
  command files until sibling issues land.
- **Follow-up**: ASK-37/38 update legacy-layout and docs assertions.

## Risks & Mitigations

- Risk: a legacy name survives in `new.md` or `plan.md` — Mitigation: tests
  assert absence of `kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, and
  `/skill:kp-issue-plan` in both files.
- Risk: plan launcher string and tests drift — Mitigation: tests read the
  canonical command file and assert `/skill:kp-issue plan` plus `--no-reuse`.
- Risk: test helper changes affect unrelated skills — Mitigation: change only
  new/plan call sites and run the affected modules plus full suite.

## References

- `docs/specs/ASK-33/brief.md` and `docs/specs/ASK-33/design.md` — dispatcher
  and bundled asset layout.
- `skills/kp-issue/SKILL.md` — command routing and `<skill-directory>` binding.
- Sibling Kanpal issues ASK-35, ASK-36, ASK-37, ASK-38 — decomposition
  boundaries.
