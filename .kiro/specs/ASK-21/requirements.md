# ASK-21 — Requirements

Source: Kanpal issue ASK-21. Format: EARS.

## User story

As a Kanpal workflow user, I need `host-runtime agent-start` to handle a Herdr
pane that already hosts an idle Pi agent, so launching an issue agent never
fails opaquely with `agent_pane_busy` and never creates duplicate work.

## Requirements

1. WHEN `agent-start` runs on the Herdr TUI runtime and `herdr agent list`
   reports an idle or done Pi agent in the requested workspace (and, when the
   issue worktree path is known, in that worktree context), THEN the adapter
   SHALL reuse that agent's pane as the launch target instead of invoking
   `herdr agent start`.
2. WHEN an agent is reused, THEN the success payload SHALL report the
   `reuse` strategy, the reused pane id as `instance_id`, and the workspace id.
3. WHEN no reusable idle Pi agent exists, THEN the adapter SHALL resolve a
   pane from `herdr pane list --workspace <workspace>` and attempt
   `herdr agent start` there.
4. WHEN the first launch attempt succeeds, THEN the success payload SHALL
   report the `launch` strategy and the launched pane id.
5. WHEN the first launch attempt fails with a pane-busy diagnostic
   (`agent_pane_busy`, "not an available shell", or equivalent), THEN the
   adapter SHALL split a second shell pane in the same workspace with
   `--no-focus`, initialize the new pane's working directory, and launch Pi
   there.
6. WHEN the fallback pane launch succeeds, THEN the success payload SHALL
   report the `fallback` strategy, the new pane id, the original busy pane id,
   and the workspace id.
7. WHEN both reuse and the fallback launch cannot complete, THEN the adapter
   SHALL return one `AGENT_START_FAILED` envelope whose message names the
   failed stage and carries redacted, bounded host diagnostics.
8. WHEN the first launch attempt fails for a non-pane reason (for example a
   denied launch), THEN the adapter SHALL report that failure without creating
   a second pane or repeating the launch.

## Constraints and edge cases

- The operation must not create a second agent when a matching idle Pi agent is
  already available.
- Pane, workspace, and instance ids must be parsed from host JSON output; the
  adapter must never synthesize an id.
- The fallback split must not steal focus.
- `agent-start` must keep the existing normalized one-line JSON envelope and
  existing error code vocabulary.
- The behavior must exist in the canonical adapter and the two vendored
  `kp-issue` copies.
- Tests must be hermetic and use stubbed `herdr` binaries with call logs.
