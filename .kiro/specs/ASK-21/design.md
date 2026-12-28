# ASK-21 — Design

## Overview

Make the Herdr TUI `agent-start` adapter deterministic when a workspace pane is
occupied by an idle Pi agent. The adapter first looks for a reusable idle Pi
agent through `herdr agent list`. If none matches, it attempts a normal launch
in the first workspace pane. If that launch fails because the pane is busy, it
splits a fresh shell pane in the same workspace and launches there. Every
success carries the strategy and instance id that were used.

## Architecture

`hr_run` keeps the same dispatch and validation. `hr_agent_start_tui` becomes a
three-stage resolver:

1. **Reuse stage** — `herdr agent list`, filtered by `agent == "pi"`,
   `agent_status in {idle, done}`, workspace id, and the issue worktree path
   when that path resolves. The pane id is the reuse target.
2. **Launch stage** — `herdr pane list --workspace <workspace>`, then
   `herdr agent start <name> --kind pi --pane <pane-id> -- <args>`, preserving
   the existing command shape.
3. **Fallback stage** — only when the launch diagnostics indicate a busy or
   non-shell pane: `herdr pane split --pane <busy-pane> --direction down
   [--cwd <worktree>] --no-focus`, parse `.result.pane.pane_id`, then retry
   `herdr agent start` against the new pane.

A shared helper, `hr_tui_reusable_agent`, parses `herdr agent list` JSON with
Python so nested/compact outputs are handled consistently. A small predicate,
`hr_pane_busy_diagnostic`, recognises the busy signatures.

## Components and interfaces

- `skills/lib/host-runtime.sh` — canonical adapter implementation.
- `skills/kp-issue-start/lib/host-runtime.sh` and
  `skills/kp-issue-finish/lib/host-runtime.sh` — self-contained vendored copies
  with identical behavior.
- `tests/test_host_runtime.py` — contract tests for reuse, fallback, and
  double-failure paths.
- `docs/host-runtime.md` — operation table, capabilities, and error guidance.

### Success payloads

Reuse:

```json
{
  "agent_name": "issue-ask-21",
  "pane_id": "w1:p2",
  "workspace_id": "w1",
  "strategy": "reuse",
  "launch_strategy": "reuse",
  "reused": true,
  "instance_id": "w1:p2",
  "agent_session": "..."
}
```

Initial launch:

```json
{
  "agent_name": "issue-ask-21",
  "pane_id": "w1:p2",
  "workspace_id": "w1",
  "strategy": "launch",
  "launch_strategy": "launch",
  "reused": false,
  "instance_id": "w1:p2"
}
```

Fallback:

```json
{
  "agent_name": "issue-ask-21",
  "pane_id": "w1:p3",
  "workspace_id": "w1",
  "strategy": "fallback",
  "launch_strategy": "fallback",
  "reused": false,
  "instance_id": "w1:p3",
  "original_pane_id": "w1:p2",
  "new_pane": true
}
```

`agent_name` remains the caller-facing name (`issue-<lowercased issue>`), while
`instance_id` identifies the concrete pane that hosts the active agent.

## Data models

No persistent model is added. The adapter consumes the existing Herdr JSON
shapes:

- `agent list` → `result.agents[]` with `agent`, `agent_status`, `pane_id`,
  `workspace_id`, `cwd`, `foreground_cwd`, and optional `agent_session.value`.
- `pane list` → panes with `pane_id`, `cwd`, and optional `workspace_id`.
- `pane split` → `.result.pane.pane_id` (also tolerate a top-level
  `pane_id`).

## Error handling

- `agent list` failure is non-fatal: it only disables reuse.
- A missing pane remains `AGENT_START_FAILED` ("no pane found").
- A non-busy `agent start` failure is returned unchanged (redacted) and never
  triggers the fallback stage.
- A busy failure followed by split failure reports both stages in the message
  and does not retry blindly.
- A busy failure followed by a failed launch on the new pane reports the new
  pane id and its redacted diagnostic.
- All diagnostics flow through `hr_diagnostic` for redaction and length
  bounding.

## Testing strategy

Add hermetic `tests/test_host_runtime.py` cases using a stubbed `herdr` binary:

1. Reuse: `agent list` returns an idle Pi agent; assert success, `strategy ==
   "reuse"`, `instance_id` equals the agent pane, and `agent start` is never
   called.
2. Fallback: `agent list` has no reusable agent, the first `agent start`
   returns `agent_pane_busy`, `pane split` returns a new pane, and the second
   launch succeeds; assert the split command and final pane.
3. Double failure: busy launch plus split failure returns
   `AGENT_START_FAILED` with both stages named.
4. Existing lifecycle and redaction tests must keep passing.

Run `python3 -m unittest tests.test_host_runtime` and the full Python suite
before commit.
