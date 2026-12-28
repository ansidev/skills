# Design — ASK-16: Workspace lookup lifecycle

## Overview

The host-runtime adapter gains a `workspace-lookup` operation dedicated to host workspace discovery. It returns a success envelope with a discriminated `data.state` for normal lifecycle outcomes; hard failures retain the adapter's existing typed error envelope. `workspace-close` accepts an already-resolved runtime identity and performs no discovery.

## Architecture

```text
kp-issue-finish
  ├─ workspace-lookup(issue, worktree path) → found | not_found | unsupported | failure
  ├─ workspace-close(found identity)         → closed | failure
  └─ workspace-lookup(issue, worktree path) → final verification
```

The adapter remains the only host integration boundary. `kp-issue-finish/SKILL.md` describes the orchestration and report evidence; no executable closeout script is added.

## Components and interfaces

### `workspace-lookup`

Inputs:

- `--issue <key>` (required)
- `--worktree-path <path>` (optional; falls back to the issue Git worktree when appropriate)

Success data:

| Runtime/outcome | `data` |
|---|---|
| TUI match | `{ "state": "found", "workspace_id": "…", "worktree_path": "…" }` |
| Desktop match | `{ "state": "found", "terminals": ["…"], "worktree_path": "…" }` |
| Managed runtime no match | `{ "state": "not_found", "worktree_path": "…" }` |
| Outside | `{ "state": "unsupported", "reason": "outside host" }` |
| Query/detection failure | existing `{ ok: false, error: { code, message } }` envelope |

The TUI implementation runs one `herdr workspace list`, matches the exact checkout path, and returns no match as `not_found`. Desktop runs one `hc ls`, finds terminals by issue label or worktree CWD, and returns their addresses in a found result.

### `workspace-close`

Inputs:

- `--workspace-id <id>` for TUI, or
- `--terminal <address>` (repeatable) for Desktop.

It does not enumerate host workspaces/terminals. A missing identity is an `INVALID_ARGS` failure. Outside remains a no-op only for backward compatibility; closeout does not call it after `unsupported` lookup.

## Error handling

- Host listing failures and malformed host payloads are returned as existing typed adapter errors.
- `not_found` is successful information, not an error and not a close result.
- A close failure preserves the identity in its error message for reporting.
- Unknown runtime remains a stop condition from runtime detection.

## Testing strategy

Contract tests use stubbed host binaries to verify each lookup state, the exact close command for a found identity, and no close command for `not_found`. Skill behavior tests assert that closeout instructions require lookup → conditional close → final lookup and that the stable report template contains distinct evidence fields.

## Decision: Explicit identity rather than a serialized lookup result

**Options considered:**

1. Pass the full lookup JSON into close.
2. Pass only the runtime identity returned by lookup.
3. Allow close to repeat lookup internally.

**Decision:** Pass explicit runtime identities.

**Rationale:** Shell invocation remains simple and auditable, avoids reparsing an untrusted serialized payload, and makes a duplicate lookup impossible inside close. Repeating lookup would recreate the ambiguity this change removes.
