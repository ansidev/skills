# wt-github-pr — Tasks

- [ ] 1. Author the `wt-github-pr` skill document
  - [x] 1.1 Establish the skill frontmatter, arguments, and `gh` prerequisite
    - _Boundary: skills/wt-github-pr/SKILL.md_
    - Create `skills/wt-github-pr/SKILL.md` with frontmatter in order `name: wt-github-pr`, a `description` containing `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>` and trigger signals for syncing a branch and opening a GitHub pull request, and `license: MIT`.
    - Document arguments `--head-branch`/`-h` (remote branch name; local branch may differ) and `--base-branch`/`-b`, accepting `--flag value` and `--flag=value`; missing/empty input reports usage and aborts; `head == base` stops; base-ref resolution (local `<base-branch>` else `origin/<base-branch>`) stops when unresolvable.
    - Make the `gh` availability check (`command -v gh`) the first workflow step, before argument validation; missing `gh` reports, asks the user to install manually with `https://cli.github.com/`, and stops immediately with no other step.
    - Done when the file exists with the three frontmatter keys in order and its workflow opens with the `gh` check before the arguments section, naming both flags, the usage abort, the equal-branch stop, and the base-ref stop.
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 2.1, 2.2, 2.3_

  - [x] 1.2 Encode the commit gate
    - _Boundary: skills/wt-github-pr/SKILL.md_
    - Define "no commit belongs to the worktree" as `git rev-list --count <base-ref>..HEAD` equal to 0.
    - Clean worktree (`git status --porcelain` empty) stops with a report; dirty worktree asks one `ask_user_question` `radio` with exactly `"Yes"`/`"No"`, `allowOther: false`, no default; `"Yes"` invokes skill `wt-commit`; `"No"`, cancelled, unanswered, invalid, or failed question aborts with no side effects; commits present skip the gate.
    - After `wt-commit`, handle both failures: if the `wt-commit` invocation itself fails, or if the commit count is still 0, report and stop without syncing or opening a PR.
    - Done when the workflow names the clean-worktree stop, the exact gate question shape, the `wt-commit` invocation, the stop-and-report when `wt-commit` fails, and the post-`wt-commit` re-check stop when the count is still 0.
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

  - [x] 1.3 Encode branch sync and the push paths
    - _Boundary: skills/wt-github-pr/SKILL.md_
    - Probe the remote head with `git ls-remote --heads origin <head-branch>`; absent → plain `git push origin HEAD:refs/heads/<head-branch>`.
    - Present → `git fetch origin <head-branch>`; plain push when `git merge-base --is-ancestor origin/<head-branch> HEAD` holds, else `git rebase origin/<head-branch>` then `git push --force-with-lease origin HEAD:refs/heads/<head-branch>`.
    - Stop and report on fetch, rebase, or push failure — show `git status`, stop without aborting, resetting, forcing, or opening a PR; leave the safety prohibitions (bare `--force`/`-f`, pushing the base branch) to the Safety rules block authored in 1.4.
    - Done when the sync step names the probe, both push paths, the lease-guarded push only on the rebase path, and the failure stop (including showing `git status` and not aborting a conflicted rebase).
    - _Requirements: 4.1, 4.2, 4.3, 4.5_

  - [ ] 1.4 Add test-first assertions for the PR description contract
    - _Boundary: tests/test_issue_skills.py skill-contract assertions_
    - Extend the existing `wt-github-pr` contract test to require a clear summary and relevant change details, factual claims grounded in commits and the selected base diff, evidence-backed verification only, no passing claims for unrun checks, and a usable minimal fallback without fabricated claims or filler.
    - Keep assertions focused on the stable behavior contract rather than requiring exact full-body wording.
    - Done when the focused test fails against the current skill because the new description contract is absent, and the failure identifies that contract.
    - _Requirements: 5.3, 5.7, 5.8, 5.9, 7.3_

  - [ ] 1.5 Encode pull request creation and the safety rules
    - _Boundary: skills/wt-github-pr/SKILL.md_
    - Derive the title from commits in `<base-ref>..HEAD` (one commit subject as-is; multiple commits → Conventional Commits title). Generate the body with a concise, consistent GitHub Markdown structure containing a clear summary and relevant change details; use commit subjects and `git diff --stat <base-ref>..HEAD` as source evidence where useful.
    - Ground every factual statement in the current branch commits and diff against the selected base. Include verification information only when supported by available evidence; never present unrun checks as passing. When source material is empty or unclear, produce a minimal usable description without fabricated claims or filler.
    - Preserve existing head/base branch selection and PR creation behavior. Run `gh pr create --head <head-branch> --base <base-branch> --title "<title>" --body-file -` with the body piped via stdin heredoc; report the printed PR URL; on failure report the error verbatim with no blind retry and no success claim.
    - State explicitly that no step may leave `gh` or git waiting on interactive input, and that `gh` is always invoked with explicit non-interactive arguments.
    - Add a Safety rules block naming the prohibitions explicitly: no `git push --force` / `-f`, no pushing to the base branch, no `git reset --hard`, no `gh-axi`, GitHub hosting only (no GitLab/Bitbucket), no automatic review/merge/issue linking, no edits to other local skills; no workflow step may present those prohibited commands as an allowed invocation.
    - Done when the PR step specifies the body structure, evidence sources, verification and unclear-source behavior, title rules, explicit creation flags, URL report, failure handling, and non-interactive behavior, while the Safety rules block states every prohibition above without any workflow step invoking them.
    - _Requirements: 4.4, 4.6, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 5.10, 6.1, 6.2, 6.3, 6.4_

- [x] 2. Register the skill in the local installer configuration
  - _Boundary: config.yaml local registration_
  - _Depends: 1_
  - Add `- name: wt-github-pr` with `state: installed` to the `repo: ./` local block, alphabetically between `wt-commit` and `wt-rebase`.
  - Done when `config.yaml` lists `wt-github-pr` between `wt-commit` and `wt-rebase` with `state: installed` and `skills/wt-github-pr/` exists.
  - _Requirements: 7.1_

- [x] 3. Document the skill in the dependency reference
  - _Boundary: docs/skill-dependencies.md entries_
  - _Depends: 1, 2_
  - Update every local-skill count statement to 14: the scope sentence ("the 13 local skills"), the directory-count sentence ("`ls skills/` yields 13 skill directories plus `lib/`"), the `./` local-skills row, the Known-gaps row ("nine of the thirteen local skills are installed" → "ten of the fourteen"), and the maintenance parity statement ("13 headings and 13 matrix rows against `ls skills/`").
  - Add the dependency matrix row for `wt-github-pr` (sibling `wt-commit` required; CLI `git` and `gh` required; no MCP servers, env vars, or host runtime) in `ls skills/` order between `wt-commit` and `wt-rebase`; add `wt-github-pr` to the shared `git` binaries row and add a `gh` shared-binaries row listing `wt-github-pr` with the purpose "syncing the head branch and creating the PR".
  - Add a `### wt-github-pr` section (required `git` and `gh` citing failing steps, sibling `wt-commit`, setup, `Host runtime: none / no vendored adapter.`).
  - Refresh the stamp at line 51 following `docs/specs/skill-dependencies/design.md` "Inventory and verification stamp", keeping the existing exact punctuation: backticks around the short sha, and a bare (unbackticked) date — `Verified against base commit `<short-sha>` on <YYYY-MM-DD> (UTC) — inventory reproduced with `ls skills/`.`, where `<short-sha>` is the authoring-time base commit (`git rev-parse --short HEAD`, equivalently `--short main` while nothing is committed in the worktree — never a commit that contains this change) and the date is the authoring UTC date.
  - Done when `docs/skill-dependencies.md` has the matrix row and `### wt-github-pr` heading in `ls skills/` order, the `gh` shared-binaries row, all five count statements read 14 (including Known-gaps "ten of the fourteen"), no stale "thirteen" local-skill statement remains, and the stamp shows the authoring-time base commit and UTC date in that exact punctuation.
  - _Requirements: 7.2_

- [x] 4. Add contract tests for the skill instructions
  - _Boundary: tests/test_issue_skills.py skill-contract assertions_
  - _Depends: 1_
  - Add static assertions in `IssueSkillBehaviorTests` covering: frontmatter and presence (1.1); argument tokens and documentation (1.2, 1.3); validation stops (1.4, 1.5, 1.6); `gh` prerequisite tokens and index order before argument validation (2.1, 2.2, 2.3); commit gate tokens, question shape, failure stops, and re-check rule (3.1–3.7); sync/push paths and failure stop (4.1–4.3, 4.5); PR flags, `--body-file`, non-interactive literal, title/body derivation, URL report, and failure reporting (5.1–5.6).
  - Scope the `gh`-before-arguments index-order assertion to the workflow body, not the whole file, because the frontmatter `description` also contains the invocation string.
  - Scope the prohibition assertions: the Safety rules block states the `git push --force`/`-f`, base-branch push, `git reset --hard`, and `gh-axi` prohibitions, states the GitHub-only scope, and states no edits to other local skills, while no workflow step gives those prohibited commands as an allowed invocation (assert forbidden invocation patterns outside the prohibition wording, not token absence) (4.4, 4.6, 6.1, 6.2, 6.3, 6.4).
  - The bare-force check must exclude the mandated lease form: use a pattern such as `git push --force(?!-with-lease)` (or `--force` followed by whitespace/end, plus `git push -f`), so `git push --force-with-lease origin HEAD:refs/heads/<head-branch>` never trips it.
  - Done when the new tests pass against `skills/wt-github-pr/SKILL.md` and fail if a required token, ordering, prohibition, or non-interactive statement is violated or removed.
  - _Requirements: 7.3, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 5.10, 6.1, 6.2, 6.3, 6.4_

- [x] 5. Add parity tests for registration and dependency documentation
  - _Boundary: tests/test_issue_skills.py registration and docs parity assertions_
  - _Depends: 2, 3, 4_
  - Must run after task 4: tasks 4 and 5 both edit `tests/test_issue_skills.py` (`IssueSkillBehaviorTests`), so they never run concurrently.
  - Assert that `config.yaml` registers `wt-github-pr` with `state: installed` between `wt-commit` and `wt-rebase`.
  - Assert that `docs/skill-dependencies.md` has the matrix row and `### wt-github-pr` heading in `ls skills/` order, the `gh` shared-binaries row, count 14 in every count statement including Known-gaps "ten of the fourteen", and no "thirteen" local-skill statement.
  - Assert a stamp line matching the backticked-sha, bare-date pattern ``Verified against base commit `[0-9a-f]{7,}` on \d{4}-\d{2}-\d{2} \(UTC\) — inventory reproduced with `ls skills/`.`` whose date is not the stale `2026-12-15` (format and freshness only — never require the short sha to be the commit that adds this change, per the stamp rule).
  - Done when the parity tests pass against the implemented config and docs and fail if an entry, count, ordering, or stamp detail is missing or stale.
  - _Requirements: 7.3, 7.1, 7.2_

- [ ] 6. Run repository verification
  - _Boundary: verification run (full test suite and config dry-run)_
  - _Depends: 2, 3, 4, 5_
  - Run `python3 -m unittest discover -s tests -p 'test_*.py'`.
  - Run `skill-manager-cli apply --dry-run` and confirm no configuration errors.
  - Confirm the change set touches no other local skill using both a committed diff against the repository default branch (e.g. `git diff --name-only main..HEAD -- skills/`) and the working tree check (`git status --porcelain --untracked-files=all -- skills/`); both must list only paths under `skills/wt-github-pr/`, so the check works whether the work is committed or still pending.
  - Done when the full suite passes, the dry-run reports no errors, and neither the diff nor the status listing shows any path under another `skills/<name>/` directory.
  - _Requirements: 7.4, 6.1_
