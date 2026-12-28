# Research & Design Decisions — ASK-33

## Summary
- **Feature**: `kp-issue` dispatcher skill with consolidated `lib/` and `scripts/`
- **Discovery Scope**: Extension (light discovery)
- **Key Findings**:
  - Host-runtime adapter copies are byte-identical across
    `skills/lib/`, `kp-issue-{plan,start,finish,rename}/lib/` (MD5
    `13c57e4b…` for `host-runtime`, `aceea99b…` for `host-runtime.sh`).
  - The five `scripts/script.sh` wrappers are not identical: each allow-lists a
    different op set (`new` has 6, `plan`/`start` 7, `finish` 8, `rename` 7 with
    `worktree-rename`/`workspace-*`). Union is 11 ops.
  - `zx-import.sh` lives only in `kp-issue-plan/scripts/`; tests and docs refer
    to `skills/lib/host-runtime.sh` and `<skill-directory>/lib/host-runtime`.
  - Tests fixture paths in `tests/test_host_runtime.py` (CLI constant, adapter
    tuple, wrapper checks, vendored parity), `tests/test_issue_skills.py`
    (`run_script`/`runtime_result` helpers, rename lib assertions, wrapper
    rejection message), and `tests/test_kp_issue_plan_zoxide.py` (`SCRIPT`).

## Research Log

### Shared asset duplication
- **Context**: Determine what moves and what differs.
- **Sources Consulted**: `skills/lib/*`, `skills/kp-issue-*/lib/*`,
  `skills/kp-issue-*/scripts/*`, `md5` comparison.
- **Findings**: `lib/host-runtime` and `lib/host-runtime.sh` are identical in
  all 5 locations; `workspace-id-for-path.sh` exists only in
  `kp-issue-finish/lib/`; `zx-import.sh` only in `kp-issue-plan/scripts/`;
  `script.sh` differs per skill only in its `case` allow-list and error message.
- **Implications**: One shared `lib/` and `scripts/` under `skills/kp-issue/`
  can absorb every copy; the consolidated `script.sh` must allow the union of
  ops and must source `../lib/host-runtime.sh`.

### Path reference convention after consolidation
- **Context**: Kept `kp-issue-<command>/SKILL.md` files reference
  `<skill-directory>/lib/host-runtime` and `<skill-directory>/scripts/...`.
- **Sources Consulted**: `skills/kp-issue-*/SKILL.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`, `AGENTS.md`, `config.yaml`.
- **Findings**: Skills are installed as sibling directories into each agent's
  skills dir (`config.yaml` `dirs` / local repo `skills:`). No path variable
  spans siblings; the stable relative form is
  `<skill-directory>/../kp-issue/lib/host-runtime`.
- **Implications**: Kept skills reference the shared location as
  `<skill-directory>/../kp-issue/lib/...` and
  `<skill-directory>/../kp-issue/scripts/...`; the `kp-issue` skill itself uses
  `<skill-directory>/lib/...` and `<skill-directory>/scripts/...`.
  `config.yaml` must install `kp-issue` alongside the five existing skills.

### Tests fixture inventory
- **Context**: Which tests break when paths move.
- **Findings**: `test_host_runtime.py` defines
  `CLI = ROOT / "skills" / "lib" / "host-runtime"`, iterates a tuple of vendor
  copies (`kp-issue-start/finish/rename`) and checks byte parity against
  `skills/lib/host-runtime.sh`; `test_issue_skills.py` resolves wrappers and
  adapters per skill (`SKILLS / skill / "scripts" / "script.sh"`,
  `SKILLS / skill / "lib" / "host-runtime"`) and asserts the rejection message
  `use ../../lib/host-runtime for host lifecycle operations` and rename lib
  files exist; `test_kp_issue_plan_zoxide.py` hardcodes
  `skills/kp-issue-plan/scripts/zx-import.sh`.
- **Implications**: Tests must target `skills/kp-issue/lib` and
  `skills/kp-issue/scripts`, and the parity test becomes an
  existence/uniqueness assertion (one adapter, no copies).

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|---|---|---|---|---|
| A. Dispatcher only | `kp-issue/SKILL.md` parses `<command>` and loads `skills/kp-issue-<command>/SKILL.md` as canonical | No instruction duplication; smallest diff | None significant while old dirs remain | Approved |
| B. Move instructions | Move workflows into `skills/kp-issue/commands/` | Physically under one skill | Rewrites five large instruction files; duplication until old dirs die | Rejected |
| C. Forwarder inversion | Old skills forward to `/kp-issue <command>` | Single entrypoint | Circular routing risk | Rejected |

## Design Decisions

### Decision: `kp-issue` skill is a pure dispatcher
- **Context**: Requirement 1 and 2.1–2.3.
- **Selected Approach**: `skills/kp-issue/SKILL.md` parses the first positional
  token as command, validates against `new|plan|start|finish|rename`, and on
  success loads the canonical instruction set at
  `skills/kp-issue-<command>/SKILL.md`, passing remaining tokens unchanged. On
  missing/unknown command it prints the five-command list and stops.
- **Rationale**: One canonical instruction set, no duplication.
- **Trade-offs**: The `kp-issue` skill depends on sibling skill directories
  being installed together.

### Decision: Single shared runtime location with sibling-relative references
- **Context**: Requirements 3.1–3.5 and 4.1.
- **Selected Approach**: `skills/kp-issue/lib/{host-runtime,host-runtime.sh,workspace-id-for-path.sh}`
  and `skills/kp-issue/scripts/{script.sh,zx-import.sh}` are the only copies.
  Kept skills call `<skill-directory>/../kp-issue/lib/host-runtime` (and
  `../kp-issue/scripts/zx-import.sh`); `kp-issue` itself uses
  `<skill-directory>/lib/host-runtime`.
- **Rationale**: Installed skill dirs are siblings; this form works both in
  repo (`skills/`) and installed.
- **Trade-offs**: A skill installed without `kp-issue` has a missing adapter —
  documented as a required co-install.

### Decision: One `script.sh` with the union allow-list
- **Context**: Requirement 3.5; five wrappers have different op sets.
- **Selected Approach**: `skills/kp-issue/scripts/script.sh` sources
  `../lib/host-runtime.sh` and accepts the 11-op union: `detect`,
  `worktree-create`, `worktree-lookup`, `worktree-remove`, `worktree-rename`,
  `agent-start`, `agent-prompt`, `workspace-get`, `workspace-lookup`,
  `workspace-rename`, `workspace-close`. Unknown op keeps the `INVALID_ARGS`
  envelope listing supported ops.
- **Rationale**: No operation lost; wrapper stays a thin compatibility shim.
- **Trade-offs**: Allow-list is broader than any single subcommand needs;
  acceptable because the adapter validates arguments per op.

### Decision: Docs and registration updates
- **Context**: Requirement 4.2–4.3.
- **Selected Approach**: Register `kp-issue` (`state: installed`) in
  `config.yaml`; update `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md` to the shared location (co-install requirement,
  wrapper/script paths, inventory count).

## Risks & Mitigations
- Risk: kept skills installed without `kp-issue` break at runtime — Mitigation:
  `config.yaml` installs `kp-issue`; docs state the co-install dependency;
  requirement 4.3 test asserts registration.
- Risk: a stale path reference survives deletion — Mitigation: grep test
  asserting no reference to `skills/lib/`, `skills/kp-issue-*/lib/`, or
  `skills/kp-issue-*/scripts/` (requirement 4.4).
- Risk: wrapper loses an op — Mitigation: union allow-list test covering all 11
  ops.

---

## Gap Analysis (kiro-validate-gap, ASK-33)

### Current State Investigation

- Skill directories under `skills/` (15 skills per `docs/skill-dependencies.md`
  inventory, asserted in `tests/test_issue_skills.py`): `kp-issue-{finish,new,plan,rename,start}`
  each carry `scripts/script.sh`; `kp-issue-{finish,plan,rename,start}` each
  carry `lib/host-runtime` + `lib/host-runtime.sh`; `kp-issue-finish/lib/` also
  has `workspace-id-for-path.sh`; `kp-issue-plan/scripts/` has `zx-import.sh`;
  `skills/lib/` has `host-runtime` + `host-runtime.sh`.
- No `skills/kp-issue/` directory exists.
- Frontmatter convention in sibling skills: `name`, `description`, `license: MIT`.
- Path convention in all kept SKILL.md files: `bash <skill-directory>/lib/host-runtime ...`
  and `bash <skill-directory>/scripts/zx-import.sh ...`; prose states the
  adapter is "vendored inside this skill at `lib/`".
- `config.yaml` local skill list includes the five `kp-issue-*` skills and
  `kp-project-new`, but no `kp-issue`.
- `docs/skill-dependencies.md` inventory has 15 skills, 11 installed, with a
  verification stamp; no `kp-issue` row or heading.
- Tests fixture per-skill paths: `tests/test_host_runtime.py` (`CLI`,
  vendored tuple, parity test, wrapper read),
  `tests/test_issue_skills.py` (`run_script`/`runtime_result`, static SKILL.md
  assertions, rename lib assertions, wrapper rejection message, inventory
  constants 15/11), `tests/test_kp_issue_plan_zoxide.py` (`SCRIPT`).

### Requirement-to-Asset Map

| Requirement | Existing asset | Status |
|---|---|---|
| 1.1–1.5 | none (`skills/kp-issue/` absent) | Missing |
| 2.1–2.2 | 5 `kp-issue-*/SKILL.md` (canonical) | Constraint: canonical sets already exist, dispatcher must reference, not copy |
| 2.3 | 5 `kp-issue-*/SKILL.md` | Constraint: path refs currently bind to per-skill `lib/` which disappears |
| 3.1–3.3 | `skills/lib/`, 4 × `kp-issue-*/lib/`, `kp-issue-finish/lib/workspace-id-for-path.sh` | Missing consolidated location; duplicates present |
| 3.4 | `skills/kp-issue-plan/scripts/zx-import.sh` | Missing consolidated location |
| 3.5 | 5 × `kp-issue-*/scripts/script.sh` (3 distinct bodies) | Missing union wrapper; per-skill op sets differ |
| 4.1–4.4 | `AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`, `config.yaml` | Constraint: docs/inventory counts (15/11) and vendoring prose must change together |
| 5.1–5.3 | 3 test modules | Constraint: existing fixtures hardcode removed paths and counts |

### Findings

- Implementation gap is real: every deliverable of ASK-33 is unimplemented in
  the working tree (spec-only worktree; `tasks.md` not yet generated after the
  task-graph sanity gate stopped the plan).
- Key integration constraint: sibling skills are installed as siblings, so
  `<skill-directory>/../kp-issue/lib/...` resolves in-repo and installed; this
  requires `kp-issue` registration in `config.yaml`.
- Inventory coupling is the most under-specified task-plan area: adding
  `skills/kp-issue/` and removing `skills/lib/` changes the skill count 15 → 16
  and installed count 11 → 12, touching `docs/skill-dependencies.md` strings and
  `test_issue_skills.py` assertions at lines ~604, ~984–1040.
- `test_host_runtime.py` vendored-adapter loop (~:983–1008) and parity test
  (~:1918–1931) must be converted to single-canonical assertions.
- Research Needed: none; constraints are all internal.

### Implementation Approach Options

- **Option A — Extend existing skills**: keep per-skill `lib/` and add dispatcher
  only. Rejected: violates 3.1–3.5 (duplicates remain).
- **Option B — Create new `skills/kp-issue/` with shared assets (preferred,
  matches design)**: create the dispatcher skill, move assets into it, delete
  duplicates and `skills/lib/`, migrate references and tests.
- **Option C — Hybrid**: create dispatcher + shared assets but temporarily keep
  per-skill wrappers as shims. Rejected: 3.2/3.5 require copies removed.

### Complexity & Risk

- Effort: **S** (file moves, one new SKILL.md, references, test fixtures).
- Risk: **Low** (no runtime behavior change; guarded by existing unittest
  suite and grep assertions).

### Recommendation for Implementation

Follow the approved design: single shared `skills/kp-issue/{lib,scripts}`,
sibling-relative references, 11-op union wrapper, `config.yaml` registration,
docs/inventory bump to 16/12, and test conversion including the two extra
fixtures found here. Task planning should fold the inventory-count and
vendored-test changes into tasks.

## Verdict

PASS — gap analysis complete; no critical issues. Implementation gaps are the
expected unimplemented scope and are fully mapped above.

---

## Gap Re-validation (kiro-validate-loop, 2026-12-24)

- Working tree checked fresh: only `.kiro/specs/ASK-33/` is untracked; no
  implementation files exist (`skills/kp-issue/` absent; `skills/lib/` and
  per-skill `lib/`/`scripts/` copies still present). Codebase state matches the
  gap analysis above.
- Requirements delta since first analysis: 4.4 scope narrowed to active files
  (`skills/`, `tests/`, `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`, `config.yaml`); historical `docs/specs/**`
  excluded. No gap item changes.
- Verdict: PASS — gap analysis current; 0 critical issues, 0 unresolved
  critical items.
