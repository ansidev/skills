#!/usr/bin/env python3
"""Export and normalize an OpenCode session without exposing reasoning parts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from typing import Any


def normalize(export: Any, session_id: str) -> dict[str, Any]:
    if not isinstance(export, dict) or not isinstance(export.get("info"), dict) or not isinstance(export.get("messages"), list):
        raise ValueError("Invalid OpenCode export: expected session info and messages")
    info = export["info"]
    if info.get("id") != session_id:
        raise ValueError("OpenCode export session ID does not match the requested ID")

    events: list[dict[str, Any]] = []
    for message in export["messages"]:
        if not isinstance(message, dict):
            continue
        message_info = message.get("info") if isinstance(message.get("info"), dict) else message
        role = message_info.get("role", message_info.get("type"))
        if role not in {"user", "assistant"}:
            continue
        parts = message.get("parts", message.get("content", []))
        if isinstance(parts, str):
            parts = [{"type": "text", "text": parts}]
        if not isinstance(parts, list):
            parts = []
        if isinstance(message.get("text"), str) and not parts:
            parts = [{"type": "text", "text": message["text"]}]
        for part in parts:
            if not isinstance(part, dict):
                continue
            kind = part.get("type")
            if kind == "text" and isinstance(part.get("text"), str) and part["text"]:
                events.append({"role": role, "content": part["text"]})
            elif kind in {"tool", "tool-invocation"}:
                state = part.get("state") if isinstance(part.get("state"), dict) else part
                call_id = part.get("callID", part.get("toolCallId"))
                events.append({"role": "assistant", "toolCalls": [{"id": call_id, "name": part.get("tool", part.get("toolName")), "arguments": state.get("input", part.get("input", {}))}]})
                output = state.get("error") if state.get("status") == "error" else state.get("output")
                if output is not None:
                    event = {"role": "tool", "toolCallId": call_id, "content": output}
                    if state.get("status") == "error":
                        event["isError"] = True
                    events.append(event)
        error = message_info.get("error", message.get("error"))
        if error:
            events.append({"role": role, "error": error})

    location = info.get("location") if isinstance(info.get("location"), dict) else {}
    time = info.get("time") if isinstance(info.get("time"), dict) else {}
    return {"session": {"id": session_id, "cwd": location.get("directory", info.get("directory")), "startedAt": time.get("created")}, "events": events}


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        print("Usage: python3 scripts/parse_opencode_session.py <session-id>", file=sys.stderr)
        return 2
    session_id = sys.argv[1]
    try:
        # A regular file avoids truncation reported for large piped OpenCode exports.
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as export_file:
            result = subprocess.run(["opencode", "session", "export", session_id], stdout=export_file, stderr=subprocess.PIPE, text=True)
            if result.returncode:
                raise ValueError(f"OpenCode export failed for {session_id}: {result.stderr.strip() or 'session not found or export unavailable'}")
            export_file.seek(0)
            export = json.load(export_file)
        print(json.dumps(normalize(export, session_id), indent=2))
    except (OSError, ValueError) as error:
        print(f"OpenCode session error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
