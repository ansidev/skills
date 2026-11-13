"""Behavioral tests for the Pi session transcript parser.

These tests fail if visible text, tool calls, session metadata, or hidden-thinking
redaction is changed unintentionally.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARSER = ROOT / "skills" / "agent-read-session" / "scripts" / "parse_pi_session.py"
OPENCODE_PARSER = PARSER.with_name("parse_opencode_session.py")


class ParsePiSessionTests(unittest.TestCase):
    def test_normalizes_visible_conversation_and_excludes_hidden_thinking(self) -> None:
        """A parser regression must not leak thinking or drop visible tool context."""
        records = [
            {
                "type": "session",
                "version": 3,
                "id": "test-session",
                "timestamp": "2026-01-01T00:00:00.000Z",
                "cwd": "/tmp/example",
            },
            {"type": "model_change", "modelId": "example-model"},
            {
                "type": "message",
                "message": {
                    "role": "user",
                    "content": [{"type": "text", "text": "Read the latest report."}],
                },
            },
            {
                "type": "message",
                "message": {
                    "role": "assistant",
                    "content": [
                        {"type": "thinking", "thinking": "hidden chain of thought"},
                        {"type": "text", "text": "I will inspect it."},
                        {
                            "type": "toolCall",
                            "id": "call-1",
                            "name": "functions.read",
                            "arguments": {"path": "/tmp/report.md"},
                        },
                    ],
                },
            },
            {
                "type": "message",
                "message": {
                    "role": "tool",
                    "toolCallId": "call-1",
                    "content": [{"type": "text", "text": "Report is ready."}],
                },
            },
            {"type": "custom", "customType": "unrelated", "data": {"ignored": True}},
        ]

        with tempfile.TemporaryDirectory() as directory:
            session_path = Path(directory) / "fixture.jsonl"
            session_path.write_text("\n".join(json.dumps(record) for record in records), encoding="utf-8")
            completed = subprocess.run(
                ["python3", str(PARSER), str(session_path)],
                check=True,
                capture_output=True,
                text=True,
            )

        transcript = json.loads(completed.stdout)
        self.assertEqual(
            transcript["session"],
            {
                "id": "test-session",
                "cwd": "/tmp/example",
                "startedAt": "2026-01-01T00:00:00.000Z",
                "version": 3,
            },
        )
        self.assertEqual(
            transcript["events"],
            [
                {"type": "model_change", "model": "example-model"},
                {"role": "user", "content": "Read the latest report."},
                {
                    "role": "assistant",
                    "content": "I will inspect it.",
                    "toolCalls": [
                        {
                            "id": "call-1",
                            "name": "functions.read",
                            "arguments": {"path": "/tmp/report.md"},
                        }
                    ],
                },
                {"role": "tool", "toolCallId": "call-1", "content": "Report is ready."},
            ],
        )
        self.assertNotIn("hidden chain of thought", completed.stdout)


class OpenCodeSessionTests(unittest.TestCase):
    def run_export(self, payload: object, session_id: str = "ses_123", exit_code: int = 0) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            directory_path = Path(directory)
            fixture = directory_path / "fixture.json"
            fixture.write_text(json.dumps(payload), encoding="utf-8")
            executable = directory_path / "opencode"
            executable.write_text(
                '#!/bin/sh\n[ "$1" = session ] && [ "$2" = export ] && [ "$3" = ses_123 ] || exit 9\n'
                f'cat "{fixture}"\nexit {exit_code}\n', encoding="utf-8"
            )
            executable.chmod(0o755)
            return subprocess.run(
                ["python3", str(OPENCODE_PARSER), session_id], capture_output=True, text=True,
                env={**os.environ, "PATH": f"{directory}{os.pathsep}{os.environ['PATH']}"},
            )

    def test_normalizes_messages_tools_and_errors_without_reasoning(self) -> None:
        payload = {"info": {"id": "ses_123", "location": {"directory": "/work"}, "time": {"created": 123}}, "messages": [
            {"type": "user", "text": "Fix it"},
            {"type": "assistant", "content": [
                {"type": "reasoning", "text": "private thought"},
                {"type": "text", "text": "Checking"},
                {"type": "tool", "callID": "call-1", "tool": "bash", "state": {"status": "completed", "input": {"command": "false"}, "output": "failed"}},
                {"type": "text", "text": "Needs a fix"},
            ], "error": {"name": "Failure", "message": "bad"}},
        ]}
        result = self.run_export(payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        transcript = json.loads(result.stdout)
        self.assertEqual(transcript["session"]["id"], "ses_123")
        self.assertEqual(transcript["session"]["cwd"], "/work")
        self.assertEqual(transcript["events"], [
            {"role": "user", "content": "Fix it"},
            {"role": "assistant", "content": "Checking"},
            {"role": "assistant", "toolCalls": [{"id": "call-1", "name": "bash", "arguments": {"command": "false"}}]},
            {"role": "tool", "toolCallId": "call-1", "content": "failed"},
            {"role": "assistant", "content": "Needs a fix"},
            {"role": "assistant", "error": {"name": "Failure", "message": "bad"}},
        ])
        self.assertNotIn("private thought", result.stdout)

    def test_legacy_parts_and_tool_error_are_visible(self) -> None:
        payload = {"info": {"id": "ses_123", "directory": "/legacy"}, "messages": [
            {"info": {"role": "assistant"}, "parts": [
                {"type": "tool", "callID": "c", "tool": "read", "state": {"status": "error", "input": {"filePath": "a"}, "error": "not found"}},
                {"type": "reasoning", "text": "secret"},
            ]},
        ]}
        result = self.run_export(payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        events = json.loads(result.stdout)["events"]
        self.assertEqual(events[1], {"role": "tool", "toolCallId": "c", "content": "not found", "isError": True})
        self.assertNotIn("secret", result.stdout)

    def test_rejects_mismatched_or_invalid_exports(self) -> None:
        for payload in ({"info": {"id": "ses_other"}, "messages": []}, {"info": {"id": "ses_123"}}, []):
            with self.subTest(payload=payload):
                result = self.run_export(payload)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(result.stdout)
                self.assertTrue(result.stderr)

    def test_reports_failed_export_and_missing_id(self) -> None:
        result = self.run_export({}, exit_code=1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("export", result.stderr.lower())
        result = subprocess.run(["python3", str(OPENCODE_PARSER)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("usage", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
