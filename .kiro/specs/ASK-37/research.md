# Research & Design Decisions: ASK-37

## Summary
- **Feature**: ASK-37 — thin compatibility entry points for legacy `kp-issue-<command>` skills.
- **Discovery Scope**: Simple addition (repository metadata and tests; no runtime logic).
- **Key Findings**:
  - All five canonical workflows already live under `skills/kp-issue/commands/<command>.md`; legacy `SKILL.md` files carry outdated copies.
  - Legacy runtime/script assets are duplicated and drifting: `scripts/script.sh` has 5 distinct MD5 hashes across the legacy skills and `skills/kp-issue/scripts/script.sh`.
  - Exactly two test modules fixture legacy assets: `tests/test_issue_skills.py` and `tests/test_host_runtime.py`.

## Research Log

### Legacy skill bodies
- **Context**: Determine what a thin redirect must replace.
- **Sources Consulted**: `skills/kp-issue-{new,plan,start,finish,rename}/SKILL.md`.
- **Findings**: Bodies range from 50 to 213 lines and mirror the canonical command files (`commands/new.md` 48, `plan.md` 151, `start.md` 122, `finish.md` 196, `rename.md` 207). Legacy frontmatter carries `name`, `description`, `license: MIT`; `kp-issue-finish` additionally carries `metadata.local-path`.
- **Implications**: Preserve the frontmatter verbatim; replace everything after the closing `---` with a short redirect.

### Duplicated legacy assets
- **Context**: Identify every directory to delete.
- **Sources Consulted**: `find skills/kp-issue* -maxdepth 3`, per-file `md5`.
- **Findings**: Legacy `lib/host-runtime` and `lib/host-runtime.sh` exist in `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`, `kp-issue-rename`; `kp-issue-finish/lib/workspace-id-for-path.sh` also exists. Every legacy skill has its own `scripts/script.sh`; `kp-issue-plan/scripts/zx-import.sh` duplicates `skills/kp-issue/scripts/zx-import.sh`. Script wrappers differ in op allow-lists (5 distinct hashes for `script.sh`).
- **Implications**: Delete `lib/` and `scripts/` from all five legacy directories. `skills/kp-issue/{lib,scripts}` and `skills/lib/` are not legacy skill directories and remain untouched.

### Test fixtures for legacy assets
- **Context**: Find every test that would fail after deletion.
- **Sources Consulted**: `grep` over `tests/` for `kp-issue-` and asset paths.
- **Findings**:
  - `tests/test_issue_skills.py:659-663` asserts legacy `lib/host-runtime` and `scripts/script.sh` exist.
  - `tests/test_host_runtime.py:88-90` lists legacy adapter copies in the `detect` adapter list.
  - `tests/test_host_runtime.py:791-793` reads legacy `scripts/script.sh` files.
  - `tests/test_host_runtime.py:985-987` iterates legacy `lib/host-runtime` copies.
  - `tests/test_host_runtime.py:1920-1923` compares legacy `lib/host-runtime.sh` copies for byte identity.
  - `tests/test_host_runtime.py:799-803` reads legacy `SKILL.md` files for removed host-function names; thin stubs satisfy this and require no legacy assets.
  - All other `kp-issue` tests already use `skills/kp-issue/{scripts,lib}`, `commands/*.md`, or `skills/lib/host-runtime`.
- **Implications**: Update the listed assertions and add tests for the redirect contract and asset absence. Do not weaken unrelated tests.

### Canonical independence from legacy paths
- **Context**: Verify deletion of a legacy directory cannot break `kp-issue`.
- **Sources Consulted**: `skills/kp-issue/SKILL.md`, `commands/*.md`, `scripts/script.sh`.
- **Findings**: `skills/kp-issue/scripts/script.sh` resolves `../lib/host-runtime.sh` relative to itself. No canonical file references a legacy `skills/kp-issue-<command>/` path (only non-path names such as `.kp-issue-finish.json` and prose names appear).
- **Implications**: A test copying only `skills/kp-issue/` to a temp directory and running `scripts/script.sh detect` proves independence. A source scan can additionally guard against legacy asset path references.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| A. Thin redirects + delete legacy assets | Legacy `SKILL.md` redirects to `/kp-issue <command>`; delete legacy `lib/`/`scripts/` | Single source of truth; satisfies issue scope; smallest maintained surface | Test fixtures must be updated in the same change | Chosen |
| B. Keep legacy scripts | Only thin the Markdown | Less test churn | Violates "no legacy `lib/` or `scripts/`"; duplication remains | Rejected |
| C. Symlink legacy assets to canonical | Replace copies with relative symlinks | No deletion | Legacy dirs still contain `lib/`/`scripts/` entries; fragile for installed copies; violates acceptance criteria | Rejected |

## Design Decisions

### Decision: Redirect wording lives in legacy files as a pointer, not a copy
- **Context**: Legacy skills remain discoverable by their `description`; the agent must follow the canonical command.
- **Alternatives Considered**:
  1. Summarize the canonical workflow in the legacy body — rejected, copies instructions.
  2. Redirect with invocation, canonical file path, and token-forwarding rule only — chosen.
- **Selected Approach**: Body states it is a compatibility entry point, names `/kp-issue <command>`, points to `skills/kp-issue/commands/<command>.md`, requires remaining tokens forwarded unchanged, and instructs to stop if the canonical skill/file is unavailable.
- **Rationale**: Minimal text; preserves legacy inputs; avoids stale behavior claims.
- **Trade-offs**: Installed skill resolution relies on the `kp-issue` skill being installed alongside; if missing, the redirect reports and stops rather than approximating a workflow.
- **Follow-up**: Tests assert redirect markers and absence of workflow headings.

### Decision: Preserve legacy frontmatter verbatim
- **Context**: Skill catalogs match on `name` and `description`; `kp-issue-finish` has a user-specific `metadata.local-path`.
- **Alternatives Considered**:
  1. Rewrite description to mention deprecation — rejected; breaks discovery expectations.
  2. Preserve frontmatter byte-for-byte — chosen.
- **Rationale**: Requirement 1.2; zero catalog-visible change.
- **Trade-offs**: `description` still describes the old behavior; acceptable until the user removes legacy entries.
- **Follow-up**: Tests assert the original descriptor keys remain.

### Decision: Leave `skills/lib/` and canonical assets untouched
- **Context**: `skills/lib/host-runtime(.sh)` is a shared non-skill directory; `skills/kp-issue/{lib,scripts}` is canonical.
- **Selected Approach**: Only delete `lib/` and `scripts/` inside `skills/kp-issue-<command>/`; adjust host-runtime test lists to keep `skills/lib` and `skills/kp-issue` copies.
- **Rationale**: Keeps the change within ASK-37 scope; sibling docs cleanup is ASK-38.
- **Follow-up**: No document edits in this change.

## Risks & Mitigations
- Risk: a test outside the two found modules still expects a legacy asset — Mitigation: run the full `unittest` suite after edits; grep for legacy asset paths confirms the list.
- Risk: copied workflow wording sneaks back into a redirect — Mitigation: tests bound redirect body length/headings and absence of canonical section markers.
- Risk: redirect references repo-only path in installed context — Mitigation: primary instruction is the `/kp-issue <command>` invocation; path is given as canonical location, and canonical dispatch uses the `kp-issue` skill directory.

## References
- `docs/specs/ASK-33/brief.md` — dispatcher and consolidated runtime scope.
- `docs/specs/ASK-34`, `ASK-35`, `ASK-36` — subcommand migration and boundary notes deferring legacy directories to ASK-37.
- `skills/kp-issue/SKILL.md` — dispatcher contract.
