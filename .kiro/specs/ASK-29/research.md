# ASK-29 — Research

## Summary

Discovery was a quick pattern check in the worktree (simple text/rename change,
no external research). Findings:

- The exit-gate wording lives in `skills/kp-issue-new/SKILL.md` lines 43–48.
- The only other tracked occurrences of `Start implementation` are
  `tests/test_issue_skills.py:100` and `docs/skill-dependencies.md:382`;
  `docs/specs/ASK-15/**` also mentions it but is historical and out of scope.
- The repository path is `docs/skill-dependencies.md`, not the
  `skills/docs/skill-dependencies.md` path named in the Kanpal issue.
- `kp-issue-new` is a `config.yaml`-managed local-repo skill (`state: installed`);
  `~/.pi/agent/skills/kp-issue-new` links to `~/.agents/skills/kp-issue-new`,
  which holds a copied `SKILL.md` synced by `skill-manager-cli`.
- Spec templates under `docs/settings/templates/specs/` only cover init files;
  design/requirements prose follows the existing `docs/specs/ASK-20/` style.

## Design decisions

- Keep the spec in `.kiro/specs/ASK-29/` per the recent per-issue convention.
- Do not touch `docs/specs/ASK-15/**` (explicitly out of scope).
- Keep the description wording factual: planning via `kp-issue-plan`, spec in
  the isolated worktree, implementation `kp-issue-start` only after approval.

## Risks

- None material; only risk is a partial rename leaving one occurrence behind,
  covered by the grep check and test assertion.
