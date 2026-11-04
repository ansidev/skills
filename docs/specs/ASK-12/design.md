# Design: stabilize Herdr workspace-list verification

## Overview

The `kp-issue-finish` adapter currently delegates workspace matching to
`workspace-id-for-path.sh`. That script correctly recognizes its supported
JSON envelopes, but returns exit status 1 for both a valid non-match and a
parse error. Its Bash callers treat every nonzero status as
`WORKSPACE_LIST_PARSE_FAILED`, turning an already-closed workspace into a
false failure.

The parser will expose three explicit outcomes:

- exit 0: exact workspace ID found (written to stdout)
- exit 1: valid payload, no exact path match
- exit 2: missing input/dependency or malformed/unsupported payload (a
  diagnostic is written to stderr)

## Architecture

```text
herdr workspace list
        |
        v
workspace-id-for-path.sh
  | found (0)       -> workspace ID
  | absent (1)      -> null / closed: 0
  | invalid (2)     -> WORKSPACE_LIST_PARSE_FAILED + diagnostics
        |
        v
worktree-lookup / workspace-close
```

`workspace-close` and `worktree-lookup` continue to own command-execution
failures (`WORKSPACE_LIST_FAILED`) and preserve their existing normalized
success results. They inspect the parser exit code rather than treating all
nonzero outcomes as parse errors.

## Components and interfaces

| Component | Responsibility |
| --- | --- |
| `skills/kp-issue-finish/lib/workspace-id-for-path.sh` | Parse supported list envelopes, produce an ID, absence, or structured parse diagnostic. |
| `hr_worktree_lookup_tui` | Return `workspace_id: null` for parser absence; surface parser failure with diagnostics. |
| `hr_workspace_close_tui` | Return `closed: 0` for parser absence; surface parser failure without attempting a close. |
| `tests/test_host_runtime.py` | Verify all result states through the public adapter contract. |

## Data model

Supported workspace records have this shape:

```json
{
  "workspace_id": "wCF",
  "worktree": { "checkout_path": "/absolute/issue/path" }
}
```

The parser accepts the current Herdr envelopes (`result.workspaces`,
`workspaces`, or a top-level list) and newline-delimited workspace records.
It does not recursively inspect arbitrary metadata. The comparison key is the
exact `checkout_path`.

## Error handling

| Situation | Adapter result |
| --- | --- |
| `herdr workspace list` exits nonzero | Existing `WORKSPACE_LIST_FAILED` |
| Valid JSON, no matching path | Existing successful null / `closed: 0` result |
| Invalid or unsupported JSON | `WORKSPACE_LIST_PARSE_FAILED` with JSON-safe parser diagnostics |
| `herdr workspace close` exits nonzero | Existing `CLOSE_FAILED` |

### Decision: distinguish parser absence by exit status

**Options considered:**

1. Treat every parser failure as absence. This would hide integration-format
   regressions.
2. Parse in the Bash callers. This duplicates format logic and risks drift.
3. Preserve a dedicated helper, but make its exit codes semantic.

**Decision:** option 3. It retains one parser implementation while allowing
callers to distinguish valid absence from invalid input.

## Testing strategy

Add contract tests using isolated Herdr stubs for:

- a valid nonmatching workspace list passed to `workspace-close`;
- the same valid absence passed to `worktree-lookup`;
- malformed list output for both operations, asserting the parse error and no
  close command; and
- the existing matching and command-failure tests as regression coverage.

Run the focused module and the full Python test suite, plus the Taskfile dry
run required by the repository instructions.
