# Implementation Plan: ASK-37

- [x] 1. (P) Rewrite the five legacy `SKILL.md` bodies as thin compatibility redirects
  - In each of `skills/kp-issue-{new,plan,start,finish,rename}/SKILL.md`, preserve the existing frontmatter block verbatim: `name` (matching the legacy skill name), `description`, `license`, and `metadata.local-path` for `kp-issue-finish`
  - Replace everything after the closing `---` with the compatibility redirect template from design.md: entry-point notice, `/kp-issue <command>`, canonical path `skills/kp-issue/commands/<command>.md`, unchanged remaining-token forwarding, stop instruction when the canonical skill/file is unavailable
  - Remove all copied arguments, rules, preconditions, steps, templates, and stop conditions; add no `##` headings and no pointer to legacy `lib/` or `scripts/`
  - Done when each legacy `SKILL.md` contains its original frontmatter and only the redirect body, and `grep -n '^## ' skills/kp-issue-*/SKILL.md` returns no matches
  - _Boundary: legacy redirect entry points_
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 2.3, 2.4_

- [x] 2. (P) Delete legacy `lib/` and `scripts/` directories
  - Delete `skills/kp-issue-new/scripts/`, `skills/kp-issue-plan/{lib,scripts}/`, `skills/kp-issue-start/{lib,scripts}/`, `skills/kp-issue-finish/{lib,scripts}/`, and `skills/kp-issue-rename/{lib,scripts}/`
  - Leave the legacy skill directories, `skills/kp-issue/{lib,scripts}/`, and `skills/lib/` intact
  - Done when `find skills -maxdepth 3 \( -path 'skills/kp-issue-*/lib' -o -path 'skills/kp-issue-*/scripts' \)` returns no matches while `skills/kp-issue/lib/host-runtime` and `skills/kp-issue/scripts/script.sh` remain
  - _Boundary: legacy asset removal_
  - _Requirements: 3.1, 3.3, 4.3, 4.4_

- [x] 3. Update and run the compatibility tests
- [x] 3.1 (P) Update `tests/test_issue_skills.py` for redirects and asset absence
  - Rework `test_kp_issue_bundles_own_runtime_and_scripts` to assert canonical assets exist and no legacy skill directory contains `lib/` or `scripts/`
  - Add redirect-contract coverage for all five legacy skills: frontmatter preserves `name` matching the legacy skill, `description`, `license`, and `metadata.local-path` for `kp-issue-finish`; body contains `/kp-issue <command>`, `skills/kp-issue/commands/<command>.md`, unchanged token forwarding, and a compatibility-entry-point marker; body contains no `##` headings, no copied argument/workflow markers, and no legacy asset path (`../lib`, `../scripts`, or `kp-issue-<command>/{lib,scripts}`)
  - Add a canonical-only temporary copy test: copy `skills/kp-issue/` to a temporary directory, verify all five `commands/<command>.md` files exist, and run the copied `scripts/script.sh detect`, asserting one `ok: true` envelope with `runtime: "outside"`
  - Ensure no test in this module reads or requires a removed legacy `lib/` or `scripts/` path
  - Done when the updated tests pass and fail if a legacy redirect, legacy asset absence, or legacy asset pointer is violated
  - _Boundary: test contract for legacy redirects and canonical independence_
  - _Depends: 1, 2_
  - _Requirements: 5.1, 5.2, 5.3, 5.5, 3.4_

- [x] 3.2 (P) Update `tests/test_host_runtime.py` to use only canonical adapters and scripts
  - Drop every legacy adapter copy (`kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`, `kp-issue-rename`) from all adapter lists and loops: the `detect` adapter list, the diagnostics loop, and the byte-identity copy tuple, leaving only `CLI` (`skills/lib/host-runtime`) and `skills/kp-issue/lib/host-runtime`
  - Retarget `test_each_issue_script_delegates_to_the_shared_runtime_boundary` to `skills/kp-issue/scripts/script.sh`
  - Limit the byte-identity tuple to `skills/lib/host-runtime.sh` and `skills/kp-issue/lib/host-runtime.sh`
  - Done when no host-runtime test reads a legacy `skills/kp-issue-<command>/{lib,scripts}` path, while legacy `SKILL.md` removed-host-function assertions still pass
  - _Boundary: test contract for host runtime assets_
  - _Depends: 1, 2_
  - _Requirements: 5.3_

- [x] 3.3 Verify full suite and scope containment
  - Run `python3 -m unittest discover -s tests -p 'test_*.py'`
  - Confirm `git status --short` shows only the five legacy `SKILL.md` files, deleted legacy `lib/` and `scripts/` entries, the two test modules, and `.kiro/specs/ASK-37/`
  - Confirm `config.yaml`, active docs, historical `docs/specs/`, `skills/kp-issue/**`, and the five legacy directories remain unchanged/present
  - Done when the suite exits 0 and the status contains no out-of-scope paths
  - _Boundary: verification_
  - _Depends: 3.1, 3.2_
  - _Requirements: 3.2, 4.1, 4.2, 4.3, 4.4, 5.4, 1.3_
