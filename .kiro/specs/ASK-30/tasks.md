# Implementation Plan: ASK-30

## Overview

Reconcile the host-runtime adapter on top of the newest vendored copy
(`kp-issue-finish`, 984 lines), add the three rename-capable operations
(`worktree-rename`, `workspace-get`, `workspace-rename`), sync every copy, and
build the `kp-issue-rename` skill that verifies, renames, sweeps references, and
reports fresh evidence. Then register and document the skill and cover the
adapter and skill with the repository's unittest suite.

Ordering: the adapter foundation (task 1) comes first so the skill's calls have a
contract. The skill package (task 2) depends on it. Registration and
documentation (task 3) touch separate files and can run in parallel once the
skill contract exists; the skill test (task 4.3) is independent of the adapter
tests (4.1, 4.2), which share `tests/test_host_runtime.py` and run sequentially.
Task 5 is the acceptance gate.

Spec: `.kiro/specs/ASK-30/` — `brief.md`, `requirements.md`, `design.md`,
`research.md`.

## Tasks

- [x] 1. Foundation: reconcile the adapter and add the rename-capable operations

- [x] 1.1 Reconcile the shared adapter from the newest vendored copy
  - Copy `skills/kp-issue-finish/lib/host-runtime.sh` (the 984-line copy with `hr_workspace_lookup_tui` and the two-state `worktree-lookup` parser) to `skills/lib/host-runtime.sh`, keeping the executable `skills/lib/host-runtime` wrapper unchanged.
  - Keep `hr_diagnostic`, the detection order, and every existing op arm unchanged.
  - Done when `skills/lib/host-runtime.sh` contains `hr_workspace_lookup_tui` and `hr_diagnostic`, and the existing `tests/test_host_runtime.py` passes against it.
  - _Boundary: shared host-runtime adapter_
  - _Requirements: 2.2, 6.6_

- [x] 1.2 Add the `worktree-rename` operation
  - Accept `--from` and `--to` options in the adapter option parser and require both for this op.
  - `herdr-tui`: resolve the old worktree/branch (`WORKTREE_NOT_FOUND`), reject an existing destination (`WORKTREE_RENAME_FAILED stage=destination-exists`), require the parent repo workspace (`REPO_WORKSPACE_NOT_FOUND`), rename the branch (`stage=git-branch`) and move the worktree (`stage=git-move`), re-open under the parent workspace with the new label (`stage=workspace-open`), move every old pane with `--new-tab` (`stage=pane-move`), close the stub tab (`stage=stub-tab-close`), close the old workspace (`stage=old-workspace-close`, `CLOSE_FAILED`), and return the design's `data` fields.
  - `herdr-tui` workspace list failures use `WORKSPACE_LIST_FAILED` / `WORKSPACE_LIST_PARSE_FAILED`; `outside` performs a git-only rename with `host_relink:"unsupported"`; `herdr-desktop` returns `RUNTIME_UNSUPPORTED` before any mutation with a message naming the manual git rename alternative.
  - Done when each runtime path returns its designed envelope, and every listed error code and stage name is reachable by a stub case.
  - _Boundary: shared host-runtime adapter_
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 1.3 Add the `workspace-get` and `workspace-rename` operations
  - Accept `--label`; `workspace-get --workspace-id W` on `herdr-tui` reads label and checkout path and answers `found`/`not_found`, `outside` returns the unsupported state, `herdr-desktop` refuses.
  - `workspace-rename --workspace-id W --label L` on `herdr-tui` renames the label, `outside` is a no-op, `herdr-desktop` refuses; add `WORKSPACE_GET_FAILED` and `WORKSPACE_RENAME_FAILED`.
  - Done when both ops answer with the design's envelopes on each runtime.
  - _Boundary: shared host-runtime adapter_
  - _Requirements: 2.2, 2.3, 2.5, 3.2, 7.1_

- [x] 1.4 Sync the reconciled adapter to the three existing vendored copies
  - Copy the final `skills/lib/host-runtime.sh` to `skills/kp-issue-plan/lib/`, `skills/kp-issue-start/lib/`, and `skills/kp-issue-finish/lib/`, leaving `skills/kp-issue-finish/lib/workspace-id-for-path.sh` untouched.
  - Done when the shared adapter and these three vendored copies are byte-identical (one checksum across those four files).
  - _Boundary: vendored adapter copies_
  - _Requirements: 6.6_

- [x] 1.5 Document the new operations in `docs/host-runtime.md`
  - Add operation rows for `worktree-rename`, `workspace-get`, and `workspace-rename`, matching capabilities rows, the three new error codes, and a stage-named-failures safety-invariant bullet.
  - Done when the tables list all three ops for every runtime and the error-code table contains the three new codes.
  - _Boundary: docs/host-runtime.md contract_
  - _Requirements: 2.2, 6.5_

- [x] 2. The `kp-issue-rename` skill

- [x] 2.1 Create the skill package with its vendored adapter and wrapper
  - Create `skills/kp-issue-rename/lib/host-runtime.sh` (copy of the reconciled adapter), `skills/kp-issue-rename/lib/host-runtime` (identical to the sibling 276-byte wrappers), and `skills/kp-issue-rename/scripts/script.sh` (compatibility wrapper sourcing the shared adapter, allowlist including `detect`, `worktree-lookup`, `worktree-rename`, `workspace-get`, `workspace-rename`, `workspace-close`, `workspace-lookup`).
  - Done when the vendored wrapper is byte-identical to `skills/kp-issue-start/lib/host-runtime`, and the script wrapper accepts the new ops and rejects unknown ops with `INVALID_ARGS`.
  - _Boundary: kp-issue-rename package_
  - _Requirements: 6.2, 7.3_

- [x] 2.2 Author the skill contract: frontmatter, arguments, rules, pre-flight, spec-folder location
  - Write ONLY these sections of `skills/kp-issue-rename/SKILL.md`: `name`/`description`/`license` frontmatter; the `/kp-issue-rename --from … --to … [--spec …] [--repo …]` invocation; parsing rules (never guess keys); numbered rules covering verify-before-mutate, adapter-only host ops via `<skill-directory>/lib/host-runtime`, missing-adapter or `runtime: "unknown"` as a stop condition, no duplicate branch/worktree/workspace, non-goals (no commit-message rewriting, no repo-wide stale-key renumbering, no Kanpal description edits unless asked), and fresh evidence; pre-flight verification (detect, Kanpal new key, old-key local artifacts, conflict checks); spec-folder location (`docs/specs/<old-key>` → `--spec` → scan; zero or multiple matches stop and ask; a folder belonging to another issue key is never renamed). Task 2.3 owns the later workflow sections and must not rewrite these.
  - The host prohibition is prose only: the document may say "never call `herdr`/`hc` directly" and name runtime ids, but must not contain command invocations matching `herdr (workspace|pane|tab|worktree|agent)\b` or `hc (ls|run|server|kill)\b`.
  - Done when the document names every stop condition including the missing-adapter stop and the non-goals, and the probe patterns find no host command invocation.
  - _Boundary: skills/kp-issue-rename/SKILL.md (contract half)_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.3, 4.2, 4.5, 5.2, 5.3, 5.4, 6.1, 6.2_

- [x] 2.3 Author propagation, sweep, verification, and report sections
  - Write ONLY the remaining sections of `skills/kp-issue-rename/SKILL.md` after 2.2's sections: host/git rename step (`worktree-rename`, `workspace-get`, label repair via `workspace-rename`, outside reporting), spec propagation (`git mv`/`mv`, `spec.json` name, titles, internal paths, history preserved), tracked reference sweep (`git grep`, preserved occurrences listed with reasons), fresh-evidence checklist (`git grep`, `git worktree list`, adapter workspace read, repository tests via the literal command `python3 -m unittest discover -s tests -p 'test_*.py'` when `tests/` exists, failed check blocks completion), report table, and absolute-path handling when run from the moved worktree.
  - Done when the checklist names the exact test command and has an evidence row per check.
  - _Boundary: skills/kp-issue-rename/SKILL.md (workflow half)_
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.3, 4.4, 5.1, 5.5, 7.1, 7.2, 7.5_

- [x] 3. Register and document the skill

- [x] 3.1 (P) Register `kp-issue-rename` in `config.yaml`
  - Add the local-provider entry ordered with the other `kp-issue-*` skills, `state: installed`.
  - Done when `config.yaml` lists the skill and `skill-manager-cli apply --dry-run` accepts it.
  - _Boundary: config.yaml_
  - _Depends: 2.1, 2.2_
  - _Requirements: 6.3, 7.4_

- [x] 3.2 (P) Add the `kp-issue-rename` record to `docs/skill-dependencies.md`
  - Add the matrix row and the `### kp-issue-rename` section, and refresh the verification stamp with commit and UTC date.
  - Update every inventory and prerequisite-list mention: the Scope line ("13 local skills"), the inventory sentence ("yields 13 skill directories plus `lib/`"), the repository table line ("the 13 local skills"), the Maintenance self-check ("13 headings and 13 matrix rows against `ls skills/`"), the Host runtime `Required by:` list, the Kanpal MCP server `Required by:` list, and the Shared binaries `Required by` cells for `git`, `bash`, and `python3`.
  - Done when all four inventory mentions state 14, the matrix and headings list 14 skills, `kp-issue-rename` appears in each named Required-by list, and the stamp names a commit and date.
  - _Boundary: docs/skill-dependencies.md_
  - _Depends: 2.2_
  - _Requirements: 6.4_

- [x] 4. Tests

- [x] 4.1 Contract tests for `worktree-rename`
  - Add tests in `tests/test_host_runtime.py` with stubbed `herdr`/`git` and call-log assertions for the `herdr-tui` command sequence, panes moved, stub tab and old workspace closed, the `outside` git-only envelope, the `herdr-desktop` refusal before mutation, the destination-exists refusal, missing worktree, missing parent repo workspace, and each stage-named failure.
  - Done when the focused test class passes and fails if the command order or flags change.
  - _Boundary: tests/test_host_runtime.py_
  - _Depends: 1.2_
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 7.3_

- [x] 4.2 Contract tests for `workspace-get`, `workspace-rename`, and vendored copies
  - Add tests for `found`/`not_found`, label rename, the `outside` no-op, and the `herdr-desktop` refusal.
  - Extend the two existing vendored-copy checks in `tests/test_host_runtime.py` — the truthy-env adapter tuple (`test_tui_truthy_environment_marker_wins_over_desktop_signals`) and the diagnostics/redaction loop (`test_vendored_adapters_define_diagnostics_and_redact_launch_failures`) — to cover `kp-issue-rename`'s `lib/host-runtime` (the shared `skills/lib/host-runtime` stays covered by the CLI tests).
  - Done when the suite asserts all five `host-runtime.sh` copies (shared + plan, start, finish, rename) define the new ops and `hr_diagnostic`, and both vendored-copy checks include `kp-issue-rename`.
  - _Boundary: tests/test_host_runtime.py_
  - _Depends: 1.3, 2.1_
  - _Requirements: 7.3, 6.6, 7.1_

- [x] 4.3 (P) Skill document and script-wrapper tests
  - Add content probes for `skills/kp-issue-rename/SKILL.md`: required sections and phrases, the literal repository test command `python3 -m unittest discover -s tests -p 'test_*.py'`, the stop conditions, and no host command invocation matching `herdr (workspace|pane|tab|worktree|agent)\b` or `hc (ls|run|server|kill)\b`; plus wrapper behavior tests for the new ops in `tests/test_issue_skills.py`.
  - Done when the tests pass and fail if a direct host command, the missing stop condition, or the test command is removed.
  - _Boundary: tests/test_issue_skills.py_
  - _Depends: 2.1, 2.2, 2.3_
  - _Requirements: 7.3, 7.4, 7.5, 6.1, 2.1, 6.2_

- [x] 5. Acceptance verification: run the suite, the dry-run, and the scope checks
  - Run `python3 -m unittest discover -s tests -p 'test_*.py'` and `skill-manager-cli apply --dry-run`.
  - Verify one checksum across all five `host-runtime.sh` copies (shared + plan, start, finish, rename), all five `lib/host-runtime` wrappers byte-identical, `ls skills/` shows 14 skill directories plus `lib/`, `docs/skill-dependencies.md` states 14 in every inventory mention and lists `kp-issue-rename` in each Required-by list, and `git status` shows only the planned files.
  - Done when both commands pass and each check has a recorded result.
  - _Boundary: repository verification_
  - _Depends: 3.1, 3.2, 4.1, 4.2, 4.3_
  - _Requirements: 7.4, 6.6, 6.2, 6.4_

## Notes

- Task 1.2 landed `stage=destination-exists` and `stage=pane-list` messages in
  `worktree-rename`; task 1.5 should list them in `docs/host-runtime.md` alongside
  the design's stage names.

- Tasks 1.1–1.5 share the adapter and its contract surface and run in order; none
  is marked `(P)`.
- Tasks 2.2 and 2.3 split one file by section; they run sequentially and each
  must leave the other's sections untouched.
- `(P)` tasks 3.1 and 3.2 touch different files and both declare their skill-side
  prerequisites; 4.3 touches a different test file than 4.1/4.2.
- Task 5 is the acceptance gate for the issue. A failing check is reported with
  its command and output, never narrated away.
