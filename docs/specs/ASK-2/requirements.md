# ASK-2 — Requirements

## User story

As a developer, I want to inspect a Pi or OpenCode session by ID so I can recover its visible history and decisions.

## Acceptance criteria

1. WHEN a user requests an existing OpenCode session by agent and ID THEN the skill SHALL return a chronological, concise transcript containing visible messages, tool calls and results, errors, and relevant decisions.
2. WHEN a session contains hidden reasoning THEN the transcript SHALL omit it.
3. WHEN an ID is missing or ambiguous or the agent is unsupported THEN the skill SHALL report a clear error without selecting an unrelated session.
4. WHEN a user requests a Pi session THEN existing default selection, discovery, and normalization behavior SHALL remain available.
5. WHEN the change is delivered THEN usage, limitations, and automated verification SHALL cover both agents.
