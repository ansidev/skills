---
name: agent-read-session
description: "Use when a user asks to read, inspect, summarize, or recover a Pi or OpenCode agent session by session ID. Supports /agent-read-session [--agent|-a pi|opencode] --session|-s <session-id>."
---

# agent-read-session

Convert a stored Pi or OpenCode session into a compact, chronological transcript that another agent can safely read and reason over. Do not dump raw session data unless the user explicitly requests it.

## Supported agents

| Agent | Source |
| --- | --- |
| `pi` | JSONL files under `~/.pi/agent/sessions/` |
| `opencode` | Installed OpenCode CLI session export |

If `--agent` is neither `pi` nor `opencode`, state that it is unsupported and stop.

## Input contract

```text
/agent-read-session --session <session-id>
/agent-read-session --agent pi --session <session-id>
/agent-read-session -a pi -s <session-id>
/agent-read-session -a opencode -s <session-id>
```

- `--agent`/`-a` is optional and defaults to `pi`.
- `--session`/`-s` is required. For Pi, use the UUID in the JSONL filename and session record. For OpenCode, use the complete session ID (typically `ses_...`). Reject missing or partial IDs; do not guess between candidates.
- Pi session directories are named after their working directories, so search recursively.

## Procedure

1. For Pi, locate matching JSONL files beneath `~/.pi/agent/sessions/`. If none match, report that the session was not found. If more than one matches, report ambiguity and stop.

   ```bash
   find ~/.pi/agent/sessions -type f -name "*_<session-id>.jsonl"
   ```

2. Parse it with the bundled normalizer. The command returns valid JSON with session metadata and normalized events.

   ```bash
   python3 scripts/parse_pi_session.py <absolute-session-path>
   ```

3. Confirm that the normalized session metadata ID exactly equals the requested ID. Report an error if it does not.

4. For OpenCode, run the bundled adapter using the complete ID instead of steps 1–3:

   ```bash
   python3 scripts/parse_opencode_session.py <session-id>
   ```

   The adapter calls `opencode session export` and checks the exported ID. Report a failed export, missing CLI, malformed output, or ID mismatch clearly; do not report a transcript after an error. Use the OpenCode installation and server that own the session. OpenCode's project-scoped `opencode session list --format json` can help find top-level IDs, but does not list all child sessions. Export child sessions separately when needed. The adapter requires a CLI version supporting `opencode session export`; OpenCode's projected export may omit historical messages after some migrations, and cannot itself prove completeness.

5. Read the normalized JSON and report the useful conversation chronologically. Include the session ID, working directory, user and assistant messages, tool calls/results, errors, test outcomes, changed paths, and user-visible decisions.

6. Keep output concise by summarizing verbose command output. Preserve exact error messages, commands, paths, IDs, URLs, and test results when they matter to the user's request.

## Normalization rules

| JSONL content | Transcript handling |
| --- | --- |
| `session` record | Keep `id`, `cwd`, start time, and version. |
| User/assistant text blocks | Keep verbatim and preserve order. |
| Assistant `toolCall` blocks | Keep tool name, call ID, and structured arguments. |
| Tool text responses | Keep as a tool event; summarize only when verbose. |
| `thinking` or `reasoning` blocks | Omit. Never expose hidden reasoning. |
| Model/thinking-level changes | Keep model changes; omit thinking-level events unless explicitly requested. |
| UI metadata, token usage, stream deltas, custom records | Omit unless they are required to explain an error. |
| Invalid JSONL lines or unknown records | Skip and mention only if parsing was materially incomplete. |

## Example

```text
/agent-read-session -a pi -s 01a19bb5-3941-7212-a457-48f5b52f27f7
```

The answer should be an agent-readable transcript and brief context summary, not raw JSONL.

## Common mistakes

- Running `ls ~/.pi/agent/sessions/ | grep <session-id>` only searches the top level; session files are nested.
- Using `ll` in a shell where it is not configured; use `ls -la` or `find`.
- Reading hidden `thinking` blocks into the transcript.
- Treating the filename match as sufficient when several files match; validate the session metadata ID before reporting a result.
