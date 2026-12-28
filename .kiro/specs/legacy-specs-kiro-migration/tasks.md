# Implementation Plan

## Task Format Template

- [x] 1. Migration safety inventory
- [x] 1.1 Enumerate the legacy and canonical spec trees and build the authoritative move plan
  - List every `docs/specs/*` folder and every existing `.kiro/specs/*` destination.
  - Classify each source folder as movable, skipped, or deferred with a reason; do not mutate files.
  - Observable completion: the plan accounts for all 28 current `docs/specs/` folders and names any skip/defer reason before any move runs.
  - _Boundary: InventoryAndSafetyGate_
  - _Requirements: 1.3, 2.3, 4.1_

- [x] 1.2 Verify candidate folders are safe to move with Git history
  - Confirm each candidate folder is tracked and contains no symlinks, submodules, nested repositories, or ignored/untracked payload that would be left behind.
  - Confirm no `.kiro/specs/<same-folder>` destination already exists for any movable folder.
  - Observable completion: a safety report lists every unsafe folder and reason, and every remaining folder is cleared for `git mv`.
  - _Boundary: InventoryAndSafetyGate_
  - _Requirements: 1.3, 2.3, 4.1_

- [x] 2. History-preserving spec tree moves
- [x] 2.1 Move every approved folder into `.kiro/specs/` without changing names or bytes
  - For each folder in the approved move list, relocate `docs/specs/<folder>/` to `.kiro/specs/<folder>/` using Git rename semantics.
  - Preserve folder names exactly; do not normalize `spec.json`, backfill missing files, or edit content during the move.
  - If any move fails, stop the batch and report the folders already moved instead of guessing rollback.
  - Observable completion: `git status` shows rename-style moves and every approved folder exists at `.kiro/specs/<same-folder>/`.
  - _Boundary: GitMoveExecutor_
  - _Depends: 1.1, 1.2_
  - _Requirements: 1.1, 1.2, 2.1, 2.2_

- [x] 2.2 Remove the legacy spec root only when it is empty
  - After the move batch, remove `docs/specs/` only if no deferred or skipped folders remain there.
  - If any folder remains, leave `docs/specs/` in place for those deferred folders.
  - Observable completion: `docs/specs/` is absent when fully migrated, or contains only explicitly deferred folders.
  - _Boundary: GitMoveExecutor_
  - _Depends: 2.1_
  - _Requirements: 1.1, 4.1_

- [x] 3. Self-referential path updates
- [x] 3.1 Update only same-folder `docs/specs/` literals inside moved markdown files
  - For each moved folder with self-references, replace boundary-aware `docs/specs/<same-folder>` literals with `.kiro/specs/<same-folder>` only under `.kiro/specs/<same-folder>/`.
  - Use an exact folder-name match with a boundary check so `ASK-3` does not match inside `ASK-30` or `ASK-33`.
  - Do not edit `spec.json` schema fields, cross-spec references, historical narrative, or missing-folder references.
  - Observable completion: a post-edit scan shows same-folder self-references now use `.kiro/specs/<same-folder>` and prefix-similar folder names are unchanged.
  - _Boundary: SelfReferenceUpdater_
  - _Depends: 2.1_
  - _Requirements: 2.2, 3.1, 3.2_

- [x] 3.2 Confirm the reference update stayed within the approved boundary
  - Review the edited-file set and remaining `docs/specs` mentions to confirm cross-spec references and historical narrative were preserved.
  - Observable completion: the diff/sweep shows `docs/specs/<other-folder>` references still present where expected and no out-of-scope files were edited.
  - _Boundary: SelfReferenceUpdater_
  - _Depends: 3.1_
  - _Requirements: 3.2_

- [ ] 4. Verification and migration report
- [ ] 4.1 Run repository tests and classify remaining legacy path references
  - Run `python3 -m unittest discover -s tests -p 'test_*.py'` in the issue worktree.
  - Sweep the repo for `docs/specs` references and classify each remaining hit as deferred live contract (`skills/kp-issue/commands/rename.md`), historical/spec-content mention, or unexpected live dependency.
  - Observable completion: the unittest suite passes and the sweep shows no unexpected live `docs/specs/` dependency.
  - _Boundary: VerificationReporter_
  - _Depends: 3.1, 3.2_
  - _Requirements: 5.1, 5.2_
  - _Blocked: unittest fails in this space-containing worktree path; tests/test_issue_skills.py reconstructs the documented launch command with an unquoted <skill-directory> substitution, so bash receives /Users/ansidev/Library/Application and exits 127 (test_documented_tui_launch_uses_created_workspace). Fix requires an out-of-scope test/doc change or a space-free checkout._

- [ ] 4.2 Collect history evidence and report the migration outcome
  - Run `git log --follow` for representative moved folders/files and capture the evidence.
  - Produce the final moved, skipped, and deferred folder report with reasons.
  - Observable completion: the report lists every folder outcome and includes `git log --follow` evidence for representative moved paths.
  - _Boundary: VerificationReporter_
  - _Depends: 3.1, 3.2_
  - _Requirements: 2.1, 4.2, 5.3_
