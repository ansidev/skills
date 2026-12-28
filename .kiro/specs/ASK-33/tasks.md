# Implementation Plan — ASK-33

- [x] 1. Stage the shared runtime bundle without removing the originals
  - Stage byte-identical copies of the adapter CLI and library from `skills/lib/`, the workspace ID helper from `kp-issue-finish`, and `zx-import.sh` from `kp-issue-plan` at the destinations in the design. Preserve executable modes. Keep the originals until all consumers and fixtures have migrated.
  - Add the shared `script.sh` sourcing `../lib/host-runtime.sh`. It delegates the 11-operation union in the design; unknown operations return the normalized `INVALID_ARGS` envelope listing supported operations and pointing to `../lib/host-runtime`.
  - Done when all five assets are available from the `kp-issue` skill root without changing the existing adapter, importer, or legacy paths.
  - _Boundary: SharedRuntimeBundle_
  - _Requirements: 3.1, 3.3, 3.4, 3.5_

- [x] 2. Add the dispatcher
  - Add `kp-issue/SKILL.md` with sibling-consistent frontmatter (`name`, `description`, `license: MIT`). Use a fixed mapping of `new`, `plan`, `start`, `finish`, and `rename` to `<skill-directory>/../kp-issue-<command>/SKILL.md`; on success the agent reads and follows that sibling file, binding `<skill-directory>` to the sibling's directory and forwarding the remaining tokens unchanged as that workflow's positional inputs. Use the repo's agent-directed convention; no programmatic skill-loader API exists.
  - Done when both missing and unknown commands report the five supported commands before any file read, workflow, or side effect, and every valid route names its single sibling `SKILL.md`, its directory rebinding, and argument forwarding without copied instructions.
  - _Boundary: KpIssueSkill_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2_

- [ ] 3. Switch consumers and test fixtures to the shared layout
- [x] 3.1 Integrate the dispatcher and shared bundle into the installed skill family
  - Keep all five legacy entrypoints and their frontmatter. Migrate every adapter and helper reference, including plan's `zx-import.sh` command to `<skill-directory>/../kp-issue/scripts/zx-import.sh` and its bundled-port wording, finish's literal repository path, new and plan's vendoring references, start's self-contained wording, and rename's skill-directory definition and preflight check. Preserve each workflow's existing missing-adapter behavior.
  - Register `kp-issue` as installed in `config.yaml`. Update `AGENTS.md` and `docs/host-runtime.md`. In `docs/skill-dependencies.md`, migrate paths and ownership wording in the legend, matrix cells, runtime and shared-binary sections, per-skill references (including the new wrapper paragraph and rename preflight), and troubleshooting. Document co-installation, add the sorted matrix row and per-skill heading, update counts from 15/11 to 16/12, remove the inventory paragraph's obsolete extra `lib/` directory, and refresh the verification stamp using repository conventions.
  - Done when the config includes the dispatcher and all five legacy skills, and live instructions and setup docs direct readers to the shared assets.
  - _Boundary: ReferenceMigration_
  - _Depends: 1, 2_
  - _Requirements: 2.3, 4.1, 4.2, 4.3, 4.4_
- [x] 3.2 Migrate tests to exercise the shared assets
  - Point `test_host_runtime.py` at the canonical CLI and wrapper. Replace the test reading wrappers from the `new`, `start`, and `finish` directories with shared-wrapper behavioral coverage in 4.2. Collapse the detection precedence adapter tuple and the vendored diagnostics/redaction loop to one adapter, preserving behavioral assertions; replace the vendored-copy parity check with the uniqueness check in 4.2.
  - Update `test_issue_skills.py` helpers, callers, the exact planning `agent-start` prefix, rename adapter invocation and file existence checks for both adapter files, wrapper error expectations, and inventory fixtures. Change `skill_inventory_order()` to enumerate directories that contain `SKILL.md` instead of excluding a hard-coded `lib/` name, so it stays correct whether or not `skills/lib/` still exists at task 3.2; update the asserted inventory size to 16 and the five exact inventory text expectations to 16 local skills, 12 installed, no top-level `lib/`, and 16 headings/matrix rows. Point `test_kp_issue_plan_zoxide.py` at the shared importer and preserve its behavior checks.
  - Done when every affected behavioral test invokes or describes the shared asset, with legacy path fixtures ready to be removed at cutover.
  - _Boundary: TestSuite_
  - _Depends: 1, 3.1_
  - _Requirements: 2.3, 3.5, 4.4, 5.1_

- [ ] 4. Retire obsolete assets and verify the cutover
- [x] 4.1 Remove the old runtime and script copies
  - Once instructions, docs and fixtures have switched, delete the obsolete adapter files from `skills/lib/` and the per-skill directories, the old workspace helper and zoxide importer, and all old wrapper scripts. Remove only the affected empty `lib/` and `scripts/` directories; keep the skill directories and their entrypoints.
  - Done when the shared bundle contains the only copies of the moved assets and only the consolidated wrapper remains for the family.
  - _Boundary: SharedRuntimeBundle_
  - _Depends: 3.1, 3.2_
  - _Requirements: 2.3, 3.1, 3.2, 3.3, 3.4, 3.5_
- [x] 4.2 Verify the installed layout contract and runtime regressions
  - Assert both `host-runtime` and `host-runtime.sh` exist under the shared `lib/` and are absent from the old top-level and every legacy skill `lib/`. Assert `zx-import.sh` exists under the shared `scripts/`, not under the old plan directory or any other legacy skill.
  - Assert `skills/lib/` no longer exists and the skill inventory contains exactly the 16 skill directories (each with `SKILL.md`).
  - Scan all active paths listed by 4.4, including every active test module; construct obsolete paths from components so the check does not match itself. Leave historical specs out of the scan. Verify live skill and documentation examples use the shared path and reject obsolete relative paths, including `<skill-directory>/lib/host-runtime` and `<skill-directory>/scripts/zx-import.sh` in legacy workflows, plus misleading local `lib/host-runtime` or `scripts/zx-import.sh` references in docs.
  - Exercise all 11 wrapper operations with existing isolated fixtures or argument validation, distinguishing dispatch from wrapper rejection; check an unknown op returns the required envelope.
  - Review the Markdown dispatcher contract statically: `skills/kp-issue/SKILL.md` exists with valid frontmatter (`name: kp-issue`, a description naming the subcommands, `license: MIT`); all five mapped targets exist with their original frontmatter; the input rule forwards the remaining tokens unchanged and rebinds `<skill-directory>` to the sibling directory; both rejection branches require listing the commands and stopping before any file read, workflow load, or mutation. Do not treat Markdown inspection as runtime execution; record that the agent-executed handoff requires a manual `/kp-issue <command>` smoke.
  - Run the three affected unittest files, then the suite required by 5.2. Run `bash -n` on each shared shell asset and `skill-manager-cli apply --dry-run` against the updated configuration. Use the existing Bash, Python, and skill manager; check they are available before running the verification commands. Do not apply a live install.
  - Done when the removed paths are absent across the approved scope, checks pass, and the dry-run includes or recognizes the co-installed dispatcher.
  - _Boundary: TestSuite_
  - _Depends: 4.1_
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3_

## Implementation Notes

- **Revision (2026-12-24)**: Review feedback changed the direction. Legacy
  `kp-issue-*` skills and `skills/lib/` are untouched (duplication accepted;
  legacy skills will be removed manually later). `skills/kp-issue/` is
  self-contained: `SKILL.md` routes to internal `commands/<command>.md` copies
  and never references other skill files; its own `lib/`, `scripts/`, and
  wrapper remain. `skills/kp-issue` was registered in `config.yaml` and
  documented in `docs/skill-dependencies.md` (inventory 16 skills / 12
  installed).
- Fixed a pre-existing stale `kp-issue-finish` closeout-report test to the
  terminal-only report contract.
