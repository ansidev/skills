# Requirements: stabilize Herdr workspace-list verification

## User story

As a maintainer closing an issue workspace through `kp-issue-finish`, I want
workspace discovery to distinguish a valid absent workspace from malformed
Herdr output, so that closeout can report a reliable outcome and diagnose
format drift.

## Acceptance criteria

1. WHEN `herdr workspace list` returns valid JSON with no exact matching
   `worktree.checkout_path`, THEN `workspace-close` SHALL return its existing
   successful `closed: 0` result without attempting a close command.
2. WHEN `herdr workspace list` returns valid JSON with no exact matching
   workspace, THEN `worktree-lookup` SHALL return the Git worktree path with
   `workspace_id: null`.
3. WHEN `herdr workspace list` returns malformed or unsupported JSON, THEN
   `workspace-close` and `worktree-lookup` SHALL return
   `WORKSPACE_LIST_PARSE_FAILED` with safe diagnostics identifying the
   unparseable output.
4. WHEN `herdr workspace list` returns an exact matching workspace, THEN the
   adapter SHALL preserve the existing close and lookup behavior.
5. WHEN a workspace list command itself fails, THEN the adapter SHALL preserve
   the existing `WORKSPACE_LIST_FAILED` behavior.
6. WHEN this behavior changes, THEN regression tests SHALL cover exact match,
   valid absence, malformed output, and command failure.

## Constraints

- Preserve the normalized JSON envelope contract.
- Match checkout paths exactly and never close an unrelated workspace.
- Limit the change to `kp-issue-finish` and its contract tests.
- Diagnostics must be JSON-safe and bounded to the command output needed to
  investigate an integration-format change.
