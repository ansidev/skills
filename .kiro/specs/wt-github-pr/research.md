# wt-github-pr — Research

## Summary

Light discovery (quick pattern check in the worktree). The feature is a new
prose skill plus registration, documentation, and tests; there is no runtime
code to integrate.

- `skills/wt-commit/SKILL.md` and `skills/wt-rebase/SKILL.md` establish the
  local `wt-*` shape: three frontmatter keys (`name`, `description`, `license`)
  in order, `## Arguments` / `## Safety rules` / `## Workflow` sections, no
  `lib/` and no `scripts/`.
- `config.yaml` local block lists local skills alphabetically with
  `repo: ./`, `provider.type: local`, `state: installed`; `wt-github-pr` slots
  between `wt-commit` and `wt-rebase`.
- `docs/skill-dependencies.md` declares a parity contract that this change
  touches in five places: scope count (line 24), directory count (line 53),
  local-skills row (line 101), dependency matrix rows (lines 74–75), shared
  `git` binaries row (line 183), the statement section list (line 494 `wt-commit`,
  line 511 `wt-rebase`), and the verification stamp. A new `gh` row under
  shared binaries is needed.
- `tests/test_issue_skills.py` mixes script-driven behavior tests (for skills
  that ship `scripts/script.sh`) with static text assertions on `SKILL.md`
  files (for prose-only skills). `wt-commit` / `wt-rebase` have no script
  tests; they are prose-only skills.
- `docs/settings/templates/specs/` holds only `init.json` and
  `requirements-init.md`; `requirements.md`, `design.md`, `research.md`, and
  `tasks.md` follow the shape of `docs/specs/ASK-29/`.
- `gh` 2.106.1 is installed locally: `gh pr create` accepts `--head`/`-H`,
  `--base`/`-B`, `--title`/`-t`, `--body`/`-b`, and `--body-file`/`-F` (`-`
  reads stdin). Without `--title`/`--body`/`--fill` it prompts interactively;
  `--head` also suppresses the "where to push / fork" prompt. `--fill` derives
  title/body from commits but is rejected by decision (title/body are derived
  explicitly so the description includes the diffstat summary).
- No local skill currently invokes `gh`; `ad-review-pr` references the sibling
  `gh-axi` skill, which is explicitly out of scope here.

## Design decisions

- **Prose-only skill.** The skill is `skills/wt-github-pr/SKILL.md` with no
  `scripts/` and no vendored `lib/host-runtime`, matching `wt-commit` and
  `wt-rebase` and the issue scope. Tests are therefore static contract
  assertions on the skill text plus the registration/documentation files.
- **Prerequisite order.** `gh` availability is checked as step 0, before
  argument parsing, so a missing `gh` never produces input-validation output
  or git side effects (2.2, 2.3).
- **Base ref resolution.** The base ref used for commit counting, title/body
  derivation, and diffstat is the first of local `<base-branch>` or
  `origin/<base-branch>` that resolves to a commit; if neither resolves, stop
  (1.6).
- **Commit gate.** "No commit belongs to the worktree" is
  `git rev-list --count <base-ref>..HEAD` equal to 0 (3.1). Uncommitted work is
  detected with `git status --porcelain` (3.2, 3.3). After `wt-commit`
  returns, the count is re-evaluated before syncing (3.7).
- **Sync algorithm.** Remote head existence is probed with
  `git ls-remote --heads origin <head-branch>`. When absent, a plain
  `git push origin HEAD:refs/heads/<head-branch>` creates it (4.1). When
  present, `git fetch origin <head-branch>` then:
  - if `git merge-base --is-ancestor origin/<head-branch> HEAD` holds, there is
    nothing to integrate and a plain push is used (4.3, fast-forward path);
  - otherwise `git rebase origin/<head-branch>` rewrites local history and,
    on success, the push uses `--force-with-lease` (4.2, 4.3 rewritten-history
    path). A rebase conflict or failure stops immediately without aborting,
    resetting, forcing, or opening a PR (4.5). Bare `--force`/`-f` is never
    used (4.4). The base branch is never a push target (4.6).
- **PR content.** The title remains derived from commits in `<base-ref>..HEAD`.
  The body uses a concise GitHub Markdown structure with a clear summary and
  relevant change details, grounded in branch commits and the selected-base
  diff. It includes verification only when evidence is available; unrun checks
  are never presented as passing. When source material is empty or unclear, the
  body stays minimally useful without fabricated claims or filler (5.2, 5.3,
  5.7–5.9). `gh pr create` retains the existing explicit `--head`, `--base`,
  `--title`, and `--body-file -` (stdin heredoc) invocation (5.1, 5.4, 5.10).
- **Build vs adopt.** Adopt the existing `gh` CLI and `git`; no wrapper script
  or new dependency is introduced.
- **Generalization/simplification.** No shared abstraction is warranted: one
  skill, one workflow. `gh-axi`, non-GitHub hosts, and review/merge/link
  automation are rejected as out of scope (6.2–6.4).
- **Test placement.** New static-content test methods are added to the
  existing `IssueSkillBehaviorTests` class in `tests/test_issue_skills.py`,
  matching the file's existing `SKILL.md` text-assertion section, and also
  assert the `config.yaml` registration and `docs/skill-dependencies.md`
  parity entries (7.1–7.3).
- **Spec location.** `.kiro/specs/wt-github-pr/` following the slug convention
  of `docs/specs/skill-dependencies/`.

## Risks

- The skill text is the product; a drift between the documented commands in
  `SKILL.md` and the strings asserted in tests would let tests pass while the
  workflow regresses. Mitigation: tests assert the concrete flags, gate
  wording, and safety prohibitions, and the design names them explicitly.
- `docs/skill-dependencies.md` parity is hand-maintained (no script checks it).
  Mitigation: the new tests assert the count, matrix row, `### wt-github-pr`
  heading, and `gh`/`git`/`wt-commit` mentions.
- `--force-with-lease` after a rebase can fail if the remote moved after the
  fetch; that failure is a stop-and-report condition, not a retry with
  `--force`.

## ASK-53 Update

- **Context**: The approved issue asks for a more useful generated PR body with
  claims reviewers can verify.
- **Sources Consulted**: Updated requirements and design in this directory;
  `skills/wt-github-pr/SKILL.md`; focused assertions in
  `tests/test_issue_skills.py`.
- **Findings**: The skill is prose-driven. Its current output contract is
  expressed in the skill text, and focused tests assert that contract rather
  than running a separate generator. The dependency reference listed 11 rows
  while `skills/` contains 14 local skill directories; `design-principles`,
  `empirical-research`, and `project-goals` were omitted. The local installer
  block still has 11 registered entries, of which seven are installed.
- **Implications**: Keep the existing files and dependencies. Update the
  description contract and focused assertions; align the dependency reference
  with all 14 repository skill directories while preserving the distinct
  installer registration count; preserve current PR branch selection and
  non-interactive creation.

### Decision: Keep description guidance in the skill
- **Context**: No runtime generator exists, and ASK-53 does not call for one.
- **Alternatives Considered**:
  1. Extend the skill instructions and their focused contract checks.
  2. Add an executable description generator.
- **Selected Approach**: Extend the existing instructions with a summary,
  relevant change details, evidence-backed verification, and a no-fabrication
  fallback for unclear source material.
- **Rationale**: This meets the issue's requested behavior within the current
  ownership boundary and does not add a runtime or dependency.
- **Trade-offs**: Static checks protect the written contract rather than
  executing an independent description builder.
- **Follow-up**: Ensure tests fail against the old instructions before updating
  the skill text.
