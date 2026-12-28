# ASK-2 — Design

## Overview and architecture

Keep the existing Pi JSONL parser and discovery instructions. Add an OpenCode adapter that invokes the installed CLI for an exact ID, validates its export, and normalizes visible transcript events into the existing session/events JSON shape.

## Components and interfaces

`parse_opencode_session.py <session-id>` runs `opencode session export <session-id>` with stdout directed to a temporary regular file, then parses it. The skill routes `--agent opencode` to this adapter and retains the Pi default. The CLI may require the server holding the session; child sessions are exported separately.

## Data models

The export contains `info` and `messages`. Support projected message text/content and legacy message `info`/`parts` shapes; emit visible text, tool calls, tool results, and errors in source order. Exclude reasoning and thinking parts. Metadata includes ID, working directory, and creation time when available.

## Decision

Use the OpenCode export interface instead of reading SQLite. Export is a documented integration boundary and avoids coupling to multiple storage schemas. It can vary across OpenCode versions and does not guarantee export of child sessions; validate the ID and document the limitation.

## Error handling

Reject missing IDs, missing CLI, failed exports, malformed JSON, unexpected shapes, and mismatched IDs. Do not return unverified or partial JSON. Never send session content to a remote service.

## Testing strategy

Use temporary fake CLI executables and hand-written exported JSON fixtures to test command invocation, normalization, failure cases, and reasoning exclusion. Run the existing Pi test and repository Python suite. Use an isolated home for Bats.
