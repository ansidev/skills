# wt-github-pr — Design

## Overview

Add one self-contained local skill, `skills/wt-github-pr/SKILL.md`, that takes
`--head-branch <head-branch>` and `--base-branch <base-branch>`, verifies the
`gh` CLI first, gates an empty-branch worktree through the `wt-commit` skill,
syncs the current branch with the remote head branch, and opens a GitHub pull
request non-interactively with a derived title and a concise, evidence-grounded
Markdown description. The same change registers the skill in `config.yaml`,
adds its entries to `docs/skill-dependencies.md`, and covers its rules with
focused tests in `tests/test_issue_skills.py`.

The skill is prose instructions executed by an agent with `git` and `gh`; there
is no runtime module, no `scripts/`, and no vendored `lib/host-runtime`.

## Architecture

No application code paths change. The change spans four tracked surfaces:
the skill document (behavior), the installer config (registration), the
dependency document (operator reference), and the test suite (contract checks).

### Workflow contract encoded in `skills/wt-github-pr/SKILL.md`

The skill text defines this ordered behavior; implementation (task 1.x) must
encode exactly these commands and stop conditions.

1. **Prerequisite check (first step, before arguments).**
   - Check `gh` on `PATH` (`command -v gh`).
   - Missing → report the problem, ask the user to install `gh` manually with
     the link `https://cli.github.com/`, stop immediately; run no other step
     (no argument validation, commit gate, sync, or PR creation).
2. **Arguments and validation.**
   - Parse `--head-branch` / `-h` and `--base-branch` / `-b`, accepting both
     `--flag value` and `--flag=value`.
   - Missing or empty value for either → report the missing input with usage
     guidance (`/wt-github-pr --head-branch <head-branch> --base-branch
     <base-branch>`) and abort before any state-changing git operation.
   - `head-branch` equal to `base-branch` → report the conflict and stop.
   - Resolve the **base ref**: first of local `<base-branch>` or
     `origin/<base-branch>` that `git rev-parse --verify --quiet <ref>^{commit}`
     resolves; if neither resolves → report and stop.
   - `head-branch` is the remote branch name; the current local branch may
     differ.
3. **Commit gate.**
   - `count = git rev-list --count <base-ref>..HEAD`.
   - `count > 0` → skip to step 4.
   - `count == 0` and `git status --porcelain` is empty → report that the
     worktree has no commit and stop.
   - `count == 0` with uncommitted changes → call `ask_user_question` once,
     `type: "radio"`, exactly two options `"Yes"` and `"No"`, `allowOther:
     false`, no `default`.
     - `"Yes"` → invoke sibling skill `wt-commit`, then re-evaluate `count`;
       if still 0 → report and stop without syncing or opening a PR.
     - `"No"`, cancelled, unanswered, invalid, or failed question → abort with
       no commit, no push, no PR.
4. **Sync.**
   - Remote head probe: `git ls-remote --heads origin <head-branch>`.
   - Remote head absent → `git push origin HEAD:refs/heads/<head-branch>`
     (creates the remote branch). Failure → report and stop.
   - Remote head present → `git fetch origin <head-branch>` (failure → report
     and stop), then:
     - `git merge-base --is-ancestor origin/<head-branch> HEAD` succeeds →
       nothing to integrate → plain `git push origin
       HEAD:refs/heads/<head-branch>`.
     - Otherwise → `git rebase origin/<head-branch>`. On conflict or failure:
       report the conflict and show `git status`, stop without aborting,
       resetting, pushing, or opening a PR. On success → `git push
       --force-with-lease origin HEAD:refs/heads/<head-branch>`.
   - Never run a bare `git push --force` / `-f`; never push to `base-branch`.
5. **Pull request creation.**
   - Commit subjects: `git log --format=%s <base-ref>..HEAD`.
   - Title: single commit → its subject as-is; multiple commits → Conventional
     Commits title synthesized from the dominant type/scope and the commit
     subjects.
   - Body: use a consistent GitHub Markdown structure with a clear summary,
     relevant change details, and verification information only when evidence is
     available. Ground factual claims in commit subjects and the diff against
     `<base-ref>`; include the changed-files summary from
     `git diff --stat <base-ref>..HEAD` when useful. If the source is empty or
     unclear, produce a minimal usable description without invented claims or
     filler.
   - Run `gh pr create --head <head-branch> --base <base-branch> --title
     "<title>" --body-file -` with the body piped via heredoc (stdin), so no
     interactive prompt can appear.
   - Report the printed PR URL. On failure → report `gh`'s error verbatim, do
     not retry blindly, do not claim success.
6. **Safety rules section** names the prohibited commands and tools as
   prohibitions — `git push --force`/`-f`, `git reset --hard`, and the `gh-axi`
   skill — and states: no push to `base-branch`, stop on rebase conflict,
   GitHub hosting only, no automatic review/merge/issue linking, no
   modification of other local skills. No workflow step may present any of the
   prohibited commands as an allowed invocation.

### Registration and documentation

- `config.yaml`: add `- name: wt-github-pr` with `state: installed` inside the
  `repo: ./` local block, alphabetically between `wt-commit` and `wt-rebase`.
- `docs/skill-dependencies.md`: update the inventory to all 14 skill
  directories, including the previously unlisted `design-principles`,
  `empirical-research`, and `project-goals` rows and per-skill sections. Record
  `design-principles` and `project-goals` as required siblings of
  `empirical-research`; update the known-gaps installed count to seven of
  fourteen based on the local config; add the matrix row
  `| \`wt-github-pr\` | — none | \`wt-commit\` (required) | \`git\` (required), \`gh\` (required) | — none | — none |`,
  add `wt-github-pr` to the shared `git` binaries row, add a `gh` row listing
  `wt-github-pr` with the purpose of syncing the head branch and creating the
  PR, add a `### wt-github-pr` section (required `git` and `gh` with which step
  fails without them, sibling `wt-commit`, setup, `Host runtime: none / no
  vendored adapter.`), update the `./` local-skills row to 14, and refresh the
  verification stamp.

## Boundary Commitments

- Owns: the content of `skills/wt-github-pr/SKILL.md`; the single `config.yaml`
  registration entry; the `docs/skill-dependencies.md` entries for this skill;
  the tests that assert this skill's contract and registration.
- Relies on but does not own: `git`, the `gh` CLI, and the sibling skill
  `wt-commit` (invoked, never edited).
- Adjacent contract: `docs/specs/skill-dependencies/` defines the dependency
  document's structure; this work adds a conforming entry and does not change
  that contract.

## Out of Boundary

- `skills/wt-commit/**`, `skills/wt-rebase/**`, and every other existing local
  skill.
- `scripts/` or `lib/host-runtime` vendoring for the new skill.
- `gh-axi`, non-GitHub hosts (GitLab, Bitbucket), and automatic PR review,
  merge, or issue linking.
- Interactive `gh auth` flows and PR template selection.
- Installer behavior beyond the one `config.yaml` entry.

## Allowed Dependencies

- `git` (required, external): commit counting, status, fetch, rebase,
  merge-base, push, log, diff.
- `gh` CLI (required, external, `https://cli.github.com/`): `gh pr create`.
- Sibling skill `wt-commit` (required by the gate path): invoked only when the
  user answers `"Yes"` to the auto-commit question.
- `ask_user_question` tool with `radio` type (runtime tool, as used by other
  `kp-issue-*` skills).
- `skill-manager-cli apply --dry-run` for configuration validation only.

## Revalidation Triggers

- Changing the `head-branch` / `base-branch` flag names or defaults.
- Changing the commit-gate question type, option labels, `allowOther`, or
  default.
- Changing the sync/push policy (e.g. dropping `--force-with-lease`, switching
  rebase to merge).
- Renaming `wt-commit` or changing how it is invoked.
- Changing the `gh` prerequisite check ordering.

## File Structure Plan

- `skills/wt-github-pr/SKILL.md` (create): the complete skill — frontmatter
  (`name`, `description`, `license`), arguments, prerequisite, safety rules,
  workflow steps, report requirements.
- `config.yaml` (modify): one local registration entry between `wt-commit` and
  `wt-rebase`.
- `docs/skill-dependencies.md` (modify): counts, matrix row, shared-binaries
  rows (`git`, `gh`), local-skills row, `### wt-github-pr` section,
  verification stamp.
- `tests/test_issue_skills.py` (modify): static contract tests for the skill
  text, config registration, and dependency documentation entries.
- `.kiro/specs/wt-github-pr/**` (create): `brief.md`, `requirements.md`,
  `research.md`, `design.md`, `tasks.md`, `spec.json`.

## Components and interfaces

| Component | Domain | Intent | Requirements | Depends on |
| --- | --- | --- | --- | --- |
| `skills/wt-github-pr/SKILL.md` | Skill instruction surface | Encodes prerequisite, validation, commit gate, sync, and PR workflow | 1.1–1.6, 2.1–2.3, 3.1–3.7, 4.1–4.6, 5.1–5.10, 6.1–6.4 | `git`, `gh`, `wt-commit`, `ask_user_question` |
| `config.yaml` entry | Installer config | Registers the skill as an installed local skill | 7.1 | `skill-manager-cli` |
| `docs/skill-dependencies.md` entries | Operator reference | Documents required tools, sibling skill, and host runtime | 7.2 | — |
| `tests/test_issue_skills.py` methods | Test surface | Asserts skill contract, registration, and docs parity | 7.3, 7.4 | `unittest` |

### Interface contract (skill text tokens asserted by tests)

The skill document must contain, verbatim where noted:

- Frontmatter keys in order: `name: wt-github-pr`, `description:` (including
  `/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>` and
  trigger signals for syncing a branch / opening a GitHub pull request),
  `license: MIT`.
- Flags: `--head-branch`, `-h`, `--base-branch`, `-b`.
- Prerequisite tokens: `gh`, `https://cli.github.com/`, and instructions to
  report, ask the user to install manually, and stop immediately.
- Gate tokens: `ask_user_question`, `radio`, `allowOther: false`, `"Yes"`,
  `"No"`, `wt-commit`.
- Sync tokens: `origin`, `git rebase`, `--force-with-lease`, `gh pr create`,
  `--head`, `--base`, `--title`, `--body-file`.
- Safety prohibitions: the Safety rules block names `git push --force` / `-f`,
  `git reset --hard`, and `gh-axi` as prohibited (the prohibition prose may
  mention these tokens), and outside that prohibition wording no workflow step
  gives them as an allowed command (tests forbid invocation patterns, not the
  tokens in the Safety rules block).

## Error handling

| Condition | Required response |
| --- | --- |
| `gh` not on `PATH` | Report, ask user to install `gh` manually with the link, stop immediately; no other step runs |
| Missing/empty `--head-branch` or `--base-branch` | Report missing input with usage guidance; abort with no state changes |
| `head-branch` equals `base-branch` | Report conflict; stop |
| Base ref unresolvable | Report; stop |
| No commits vs base, clean worktree | Report; stop |
| No commits vs base, uncommitted changes, `"Yes"` | Invoke `wt-commit`; re-check count; if still 0 report and stop |
| No commits vs base, uncommitted changes, `"No"`/cancel/invalid | Abort; no commit, push, or PR |
| `git fetch`, `git rebase`, or `git push` fails | Stop; report failing operation and repository state; no reset, force, or PR |
| `gh pr create` fails | Report error verbatim; no blind retry; no success claim |

## Testing strategy

Tests are static-content assertions in `tests/test_issue_skills.py`
(`IssueSkillBehaviorTests`), matching the existing prose-skill test style;
there is no script to execute. Each item is derived from requirements:

- **Presence and frontmatter (1.1):** file exists; first three frontmatter keys
  are `name`, `description`, `license`; `name: wt-github-pr`; description
  contains the invocation form; `license: MIT`.
- **Arguments (1.2–1.3):** text mentions `--head-branch`, `-h`,
  `--base-branch`, `-b`, and documents head as the remote branch name with the
  local branch allowed to differ.
- **Input validation (1.4–1.6):** text documents abort on missing input, stop
  on equal head/base, and base-ref resolution/stop.
- **Prerequisite (2.1–2.3):** `gh` prerequisite documented with
  `https://cli.github.com/`; the `gh` check appears before argument validation
  in the document text (index-order assertion).
- **Commit gate (3.1–3.7):** `ask_user_question` + `radio` +
  `allowOther: false` + `"Yes"`/`"No"` + `wt-commit`; clean-worktree stop rule;
  re-check/stop after `wt-commit`.
- **Sync (4.1–4.6):** creation push, fetch + `git rebase`, `--force-with-lease`
  only path, no allowed bare push `--force`/`-f` (assert the Safety rules block
  states the prohibition and no workflow step uses it), base-branch never a
  push target.
- **PR creation (5.1–5.10):** `gh pr create` with `--head`, `--base`,
  `--title`, `--body-file -`, non-interactive assertion, URL reporting, and
  failure handling. Static contract checks verify the description has summary,
  change-detail, and evidence-based verification guidance; they also check that
  claims are grounded in commits and the base diff, unrun checks are not called
  passing, and unclear source material yields no fabricated claims or filler.
- **Boundaries (6.1–6.4):** Safety rules block prohibits `gh-axi`, names
  `git reset --hard` as prohibited, and states no automatic review, merge, or
  issue linking; no workflow step invokes `gh-axi` or edits another skill.
- **Registration and docs (7.1–7.2):** `config.yaml` contains the entry with
  `state: installed` between `wt-commit` and `wt-rebase`;
  `docs/skill-dependencies.md` has the matrix row, the `### wt-github-pr`
  heading, the `gh` shared-binaries row, all 14 directory rows/headings and
  count statements (including the Known-gaps row "seven of the fourteen"), the
  refreshed verification stamp (base commit, date, `ls skills/` inventory), and no
  stale "thirteen" local-skill statement.
- **Suite (7.4):** `python3 -m unittest discover -s tests -p 'test_*.py'` passes;
  `skill-manager-cli apply --dry-run` reports no config error.

## Requirements traceability

- 1.1 → `skills/wt-github-pr/SKILL.md` frontmatter; test: presence/frontmatter.
- 1.2 → Arguments section flag parsing; test: argument tokens.
- 1.3 → Arguments section input definitions; test: head/base documentation.
- 1.4 → Arguments validation stop rule; test: missing-input rule.
- 1.5 → `head == base` stop; test: equal-branch rule.
- 1.6 → base-ref resolution stop; test: unresolved base rule.
- 2.1 → prerequisite documentation; test: `gh` + install link.
- 2.2 → step 0 ordering; test: index-order assertion.
- 2.3 → missing-`gh` stop-only rule; test: stop-immediately wording.
- 3.1 → commit counting definition; test: `<base-ref>..HEAD` count rule.
- 3.2 → clean empty worktree stop; test: clean-worktree rule.
- 3.3 → `ask_user_question` radio gate; test: gate token assertions.
- 3.4 → `"Yes"` → `wt-commit` → continue; test: `wt-commit` invocation text.
- 3.5 → `"No"`/cancel/invalid abort; test: abort wording.
- 3.6 → commits present skips gate; test: skip-gate wording.
- 3.7 → post-`wt-commit` re-check and stop; test: re-check rule.
- 4.1 → remote-absent creation push; test: creation push text.
- 4.2 → fetch + rebase + push when remote exists; test: rebase text.
- 4.3 → plain push on fast-forward, `--force-with-lease` after rewrite; test:
  push-policy text.
- 4.4 → no allowed bare `git push --force`/`-f`; test: Safety rules block
  states the prohibition and no workflow step uses it.
- 4.5 → fetch/rebase/push failure stop; test: failure-stop text.
- 4.6 → base branch never pushed; test: safety rule text.
- 5.1 → `gh pr create --head --base` explicit title/body; test: command tokens.
- 5.2 → title derivation rule; test: title rule text.
- 5.3 → structured GitHub Markdown body; test: summary and change-detail
  guidance.
- 5.4 → `--body-file -` non-interactive; test: absence of interactive prompt
  path and presence of explicit title/body-file.
- 5.5 → URL report; test: report text.
- 5.6 → failure reported verbatim, no blind retry; test: failure wording.
- 5.7 → factual claims grounded in branch commits and base diff; test:
  evidence-source guidance.
- 5.8 → verification only when evidence is available; test: unrun checks are
  not passing.
- 5.9 → unclear source fallback; test: minimal usable body without fabricated
  claims or filler.
- 5.10 → preserve branch selection and non-interactive creation; test: existing
  creation assertions remain.
- 6.1 → `wt-commit` invoked only, no other skill edits; test: no edits to
  other skill dirs in the change set / safety wording.
- 6.2 → `gh` CLI not `gh-axi`; test: `gh-axi` prohibited in the Safety rules
  block and absent from any workflow step invocation.
- 6.3 → GitHub-only scope; test: out-of-scope wording.
- 6.4 → no auto review/merge/linking; test: prohibition text.
- 7.1 → `config.yaml` entry; test: config placement/state assertion.
- 7.2 → `docs/skill-dependencies.md` entries; test: all 14 matrix rows and
  per-skill headings, `gh` row, count 14 in all inventory statements (including
  Known-gaps "seven of the fourteen"), no stale "thirteen" statement, and a
  refreshed stamp.
- 7.3 → tests above exist in `tests/test_issue_skills.py`.
- 7.4 → full suite command passes; run after implementation.
