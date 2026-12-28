# Design: ASK-37

## Overview

Replace the five legacy `kp-issue-<command>` skill bodies with thin
compatibility redirects to the canonical `/kp-issue <command>` workflow, delete
the duplicated legacy `lib/` and `scripts/` trees, and retarget the tests that
fixture those copies. No canonical workflow, asset, configuration, or document
changes.

### Goals
- Legacy skills stay present, keep their frontmatter, and forward callers to
  the canonical subcommand.
- `skills/kp-issue/` remains the single location for workflow instructions,
  host-runtime adapters, and scripts.
- Tests enforce the redirect and absence of legacy assets; the full suite passes.

### Non-Goals
- Removing legacy skill directories or `config.yaml` entries.
- Editing `docs/`, canonical `skills/kp-issue/` files, or historical specs.
- Changing any `kp-issue` subcommand behavior or routing.

## Boundary Commitments

### This Spec Owns
- The post-frontmatter body of the five legacy `SKILL.md` files.
- Removal of `lib/` and `scripts/` from the five legacy skill directories.
- Test assertions covering legacy redirects, legacy asset absence, and
  canonical independence from legacy directories.

### Out of Boundary
- `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`,
  `docs/skill-dependencies.md`, `README.md`, and `docs/specs/` history.
- `skills/kp-issue/SKILL.md`, `skills/kp-issue/commands/`,
  `skills/kp-issue/lib/`, `skills/kp-issue/scripts/`, and `skills/lib/`.
- Deleting any legacy skill directory.

### Allowed Dependencies
- `skills/kp-issue/commands/<command>.md` as the canonical instruction set.
- `skills/kp-issue/lib/host-runtime(.sh)` and
  `skills/kp-issue/scripts/script.sh` as the canonical adapter/scripts.
- Existing `tests/test_issue_skills.py` and `tests/test_host_runtime.py`
  helpers and fixtures.

### Revalidation Triggers
- Any change to the legacy frontmatter or redirect wording changes the
  compatibility entry-point contract.
- Any new test or script that reads `skills/kp-issue-<command>/{lib,scripts}`
  violates the single-asset location rule.
- Removal of a legacy directory by the user must remain safe for `kp-issue`.

## Architecture

Legacy skills become one-hop pointers. The canonical `kp-issue` skill and its
assets remain unchanged and have no path dependency on legacy directories.

```mermaid
flowchart LR
  L[legacy kp-issue-command SKILL.md] -->|redirects with unchanged inputs| K[kp-issue dispatcher]
  K --> C[kp-issue commands command.md]
  C --> A[kp-issue bundled lib and scripts]
```

## File Structure Plan

### Modified Files
- `skills/kp-issue-new/SKILL.md` — keep frontmatter; replace body with redirect
  to `/kp-issue new`.
- `skills/kp-issue-plan/SKILL.md` — keep frontmatter; replace body with redirect
  to `/kp-issue plan`.
- `skills/kp-issue-start/SKILL.md` — keep frontmatter; replace body with redirect
  to `/kp-issue start`.
- `skills/kp-issue-finish/SKILL.md` — keep frontmatter (including
  `metadata.local-path`); replace body with redirect to `/kp-issue finish`.
- `skills/kp-issue-rename/SKILL.md` — keep frontmatter; replace body with
  redirect to `/kp-issue rename`.
- `tests/test_issue_skills.py` — replace legacy asset existence assertions with
  canonical asset, redirect-contract, and legacy-absence tests; add a
  canonical-copy independence test.
- `tests/test_host_runtime.py` — drop legacy copies from adapter lists and
  retarget the issue-script delegation check to `skills/kp-issue/scripts/script.sh`.

### Deleted Directories
- `skills/kp-issue-new/scripts/`
- `skills/kp-issue-plan/lib/`, `skills/kp-issue-plan/scripts/`
- `skills/kp-issue-start/lib/`, `skills/kp-issue-start/scripts/`
- `skills/kp-issue-finish/lib/`, `skills/kp-issue-finish/scripts/`
- `skills/kp-issue-rename/lib/`, `skills/kp-issue-rename/scripts/`

## Components and Interfaces

### Component: Legacy redirect entry point (`SKILL.md`)

| Field | Detail |
|-------|--------|
| Intent | Preserve skill catalog discovery while routing to canonical instructions |
| Requirements | 1.1, 1.2, 2.1, 2.2, 2.3, 2.4 |
| Files | Five `skills/kp-issue-<command>/SKILL.md` |

**Contract**
- Frontmatter: current blocks remain verbatim (`name`, `description`,
  `license`, and `metadata` for `finish`).
- Body template (with `<command>` and legacy name substituted):

```markdown
# kp-issue-<command> compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue <command>` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/<command>.md`) and forward every token supplied
after `/kp-issue-<command>` unchanged, in the same order, as the inputs to
`/kp-issue <command>`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
```

- Invariants: no `##` sections, no canonical argument lists, rules, steps,
  templates, or stop conditions; no reference to a legacy `lib/` or `scripts/`
  directory.

### Component: Legacy asset removal

| Field | Detail |
|-------|--------|
| Intent | Eliminate duplicated runtime and script implementations |
| Requirements | 3.1, 3.2, 3.3, 3.4, 4.3, 4.4 |
| Actions | Delete `lib/` and `scripts/` under every legacy skill directory |

`skills/kp-issue/lib/`, `skills/kp-issue/scripts/`, and `skills/lib/` are not
touched. Canonical scripts resolve their own directory, so no path inside
`skills/kp-issue/` may point at a legacy skill directory.

### Component: Test contract updates

| Field | Detail |
|-------|--------|
| Intent | Enforce redirect, asset absence, and canonical independence |
| Requirements | 5.1, 5.2, 5.3, 5.4, 5.5, 4.1, 4.2 |

**`tests/test_issue_skills.py`**
- Rework `test_kp_issue_bundles_own_runtime_and_scripts` to assert canonical
  assets exist and no legacy directory contains `lib/` or `scripts/`.
- Add a redirect-contract test per legacy skill: frontmatter retains `name`
  (matching the legacy skill name), `description`, and `license` (plus
  `metadata.local-path` for `kp-issue-finish`); body contains
  `/kp-issue <command>`, `skills/kp-issue/commands/<command>.md`, the unchanged
  token-forwarding rule, and a compatibility-entry-point marker; body has no
  `##` headings and does not contain canonical argument lines or workflow
  headings.
- Add a canonical-only copy test: copy `skills/kp-issue/` to a temporary
  directory, verify all five `commands/<command>.md` files exist, and run the
  copied `scripts/script.sh detect`; assert one `ok: true` JSON envelope with
  runtime `outside` (using the hermetic test environment).

**`tests/test_host_runtime.py`**
- Adapter list in `test_tui_truthy_environment_marker_wins_over_desktop_signals`:
  keep only `CLI` (`skills/lib/host-runtime`) and
  `skills/kp-issue/lib/host-runtime`.
- `test_each_issue_script_delegates_to_the_shared_runtime_boundary`: read the
  canonical `skills/kp-issue/scripts/script.sh`; keep the `host-runtime.sh`
  assertion and the removed-wt-switch assertion.
- `test_vendored_adapters_define_diagnostics_and_redact_launch_failures`: loop
  only over `kp-issue`.
- `test_all_vendored_host_runtime_copies_are_byte_identical_and_define_rename_ops`:
  copies tuple contains only `skills/lib/host-runtime.sh` and
  `skills/kp-issue/lib/host-runtime.sh`.
- Leave `test_no_skill_md_references_removed_host_functions` reading legacy
  `SKILL.md` files: thin stubs must still contain none of those removed names.

## Requirements Traceability

| Requirement | Summary | Components | Files |
|-------------|---------|------------|-------|
| 1.1–1.3 | Legacy skills present, frontmatter preserved, config entries kept | Legacy redirect entry point | five legacy `SKILL.md`; `config.yaml` unchanged |
| 2.1–2.4 | Thin redirect with unchanged input forwarding, no copied workflow, no legacy asset pointer | Legacy redirect entry point | five legacy `SKILL.md` |
| 3.1–3.4 | Legacy `lib/`/`scripts/` absent; canonical assets untouched; no legacy dependency; deletion-safe | Legacy asset removal; canonical independence test | deleted legacy dirs; `skills/kp-issue/**`; `tests/test_issue_skills.py` |
| 4.1–4.4 | Config, docs, canonical files, and legacy directories unchanged | Boundary commitments | `config.yaml`, docs, `skills/kp-issue/**`, legacy dirs |
| 5.1–5.5 | Tests enforce redirect, absence, no removed-copy fixtures, full suite, canonical-without-legacy behavior | Test contract updates | `tests/test_issue_skills.py`, `tests/test_host_runtime.py` |

## Testing Strategy

- Redirect contract tests for all five legacy `SKILL.md` files (frontmatter,
  redirect markers, no workflow headings).
- Asset-absence assertions over every `skills/kp-issue-<command>/` directory.
- Canonical-only temporary-copy test for dispatcher/script independence.
- Updated host-runtime tests verify adapter parity and diagnostics using only
  `skills/lib` and `skills/kp-issue`.
- Final verification: `python3 -m unittest discover -s tests -p 'test_*.py'`,
  plus scope check via `git status --short` confirming no changes outside the
  five legacy `SKILL.md` files, deleted legacy `lib/`/`scripts/`, tests, and
  `.kiro/specs/ASK-37/`.

## Risks & Mitigations

- Risk: another test reads a legacy asset path not found by grep — Mitigation:
  full suite run after edits; grep for `kp-issue-<command>/{lib,scripts}` in `tests/`.
- Risk: redirect text drifts into a workflow copy — Mitigation: heading and
  marker assertions.
- Risk: installed context lacks the repo-relative `skills/` path — Mitigation:
  primary instruction names the `/kp-issue <command>` skill workflow; path is
  identified as canonical source location.
