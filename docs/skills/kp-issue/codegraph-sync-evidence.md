# ASK-67 CodeGraph sync verification

## TDD evidence

Test: `tests/test_issue_skills.py::IssueSkillBehaviorTests.test_kp_issue_plan_runs_codegraph_sync_from_worktree_and_propagates_failures`.

- RED command: `python3 -m unittest tests.test_issue_skills.IssueSkillBehaviorTests.test_kp_issue_plan_runs_codegraph_sync_from_worktree_and_propagates_failures`
- RED result: `FAIL (failures=1)` while the CodeGraph step was removed. The assertion reported that `codegraph-sync` was absent from the worktree setup.
- GREEN command: same focused command after restoring the workflow step.
- GREEN result: `Ran 1 test ... OK`.

The test extracts the command from `skills/kp-issue/commands/plan.md` and runs it through zsh with a stubbed `codegraph` executable.

## Observed behavior

| Scenario | `codegraph` calls | Command exit |
| --- | --- | ---: |
| New worktree without `.codegraph` | `init`, `index` | 0 |
| Worktree already has `.codegraph` | `index` | 0 |
| `codegraph init` returns 23 | `init` | 23; `index` is skipped |
| `codegraph index` returns 24 | `init`, `index` | 24 |

Full suite command: `python3 -m unittest discover -s tests -p 'test_*.py'`.

Observed result: `Ran 179 tests ... OK`.

## Kanpal status evidence

After commit `d9fda2c`, a fresh Kanpal MCP `kanpal_get_issue({"key":"ASK-67"})` response for issue ID `01a2d615-15b4-751c-a2bd-95a41636e451` returned `key: ASK-67`, `status: in-review`, and `updated_at: 2027-01-02T11:35:19Z`. A post-commit `kanpal_update_issue` reassertion and a second fresh `kanpal_get_issue` both returned `in-review` with the same timestamp. Kanpal comment `01a2d62a-1c04-75cc-9d4c-588414606b7a` records the code and test evidence.
