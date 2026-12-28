# Requirements — ASK-16: Workspace lookup lifecycle

## Overview

Separate host workspace discovery from host workspace closure so closeout can report an unambiguous lifecycle state and never attempt to close an absent workspace.

## User stories

- As an issue closer, I want a structured workspace lookup result so that an absent workspace is distinguishable from a close operation that did nothing.
- As an issue closer, I want close to operate only on a workspace identity returned by a successful lookup so that unrelated or absent workspaces are never targeted.
- As a reviewer, I want cleanup and final-verification evidence presented independently so that I can tell whether cleanup ran and whether the workspace is absent afterward.

## Acceptance criteria

1. WHEN a managed runtime finds the issue workspace THEN the adapter SHALL return `state: found` with the runtime-specific workspace identity and worktree path.
2. WHEN a managed runtime finds no matching issue workspace THEN the adapter SHALL return `state: not_found` without attempting a close.
3. WHEN the runtime is outside host management THEN the adapter SHALL return `state: unsupported` as an explicit successful lookup result.
4. WHEN runtime discovery or host querying fails THEN the adapter SHALL return a typed lookup failure envelope rather than report `not_found`.
5. WHEN closeout cleanup receives a `found` lookup THEN it SHALL invoke close once using that lookup's explicit identity.
6. WHEN closeout cleanup receives `not_found` or `unsupported` THEN it SHALL not invoke close.
7. WHEN cleanup is complete THEN closeout SHALL perform one final lookup and report its state separately from the cleanup lookup and any close result.
8. WHEN rendering the closeout report THEN it SHALL distinguish workspace closed, workspace not found, and lookup or close failure.
9. Existing TUI, desktop, outside, and unknown-runtime safety behavior SHALL remain intact.

## Edge cases and constraints

- A malformed or failed workspace-list response is a lookup failure, never `not_found`.
- The TUI lookup must match only a workspace whose checkout path equals the issue worktree path.
- Desktop lookup must retain the existing label and worktree-CWD matching safety boundary.
- The lookup and close operations use only the host-runtime adapter; closeout instructions must not introduce direct `herdr` or `hc` calls.
- No unrelated workspace or terminal may be closed.

## Out of scope

- Changing Git worktree discovery or removal behavior.
- Changing Kanpal status transitions or merge behavior.
