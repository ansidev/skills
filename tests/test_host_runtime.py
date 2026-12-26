"""Contract tests for the kp-issue host-runtime integration boundary."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "skills" / "lib" / "host-runtime"


class HostRuntimeContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.bin = Path(self.temp.name) / "bin"
        self.bin.mkdir()
        # Hermetic by construction: the invoking shell's HERDR_ENV, PATH, and
        # live host binaries must never influence detection under test.
        env = os.environ.copy()
        env.pop("HERDR_ENV", None)
        self.base_env = env | {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "HR_WORKTREE_ROOT": str(Path(self.temp.name) / "worktrees"),
            "TERM_PROGRAM": "tern",
            "TERN_PANE": "pane-1",
            "TERN_EXE": "/usr/local/bin/tern",
            "HERDR_WORKSPACE_ID": "w1",
            "HERDR_TAB_ID": "t1",
            "HERDR_PANE_ID": "p1",
        }
        self.worktree_root = Path(self.temp.name) / "worktrees"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def stub(self, name: str, body: str) -> None:
        path = self.bin / name
        path.write_text(f"#!/usr/bin/env bash\n{body}\n")
        path.chmod(0o755)

    def stub_desktop(self, body: str) -> None:
        self.stub("herdr-app", body)
        self.base_env |= {
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        }

    def fixture_repo(self, name: str = "fixture-repo") -> Path:
        """A small real git repo (one commit on main) for worktree ops."""
        repo = Path(self.temp.name) / name
        repo.mkdir()
        for cmd in (
            ["git", "init", "-b", "main", str(repo)],
            ["git", "-C", str(repo), "config", "user.email", "t@example.com"],
            ["git", "-C", str(repo), "config", "commit.gpgsign", "false"],
            ["git", "-C", str(repo), "config", "user.name", "t"],
            ["git", "-C", str(repo), "commit", "--allow-empty", "-m", "seed"],
        ):
            subprocess.run(cmd, check=True, capture_output=True)
        return repo

    def run_cli(self, *args: str, env: dict[str, str] | None = None, cwd: str | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(CLI), *args],
            text=True,
            capture_output=True,
            env=env or self.base_env,
            cwd=cwd,
            check=False,
        )

    def result(self, *args: str, env: dict[str, str] | None = None, cwd: str | None = None) -> tuple[subprocess.CompletedProcess[str], dict]:
        completed = self.run_cli(*args, env=env, cwd=cwd)
        return completed, json.loads(completed.stdout)

    def test_detect_without_session_markers_returns_unknown(self) -> None:
        completed, result = self.result("detect", env=self.base_env | {
            "TERM_PROGRAM": "",
            "TERN_PANE": "",
            "TERN_EXE": "",
        })
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_detects_tui_from_environment_and_herdr_binary(self) -> None:
        self.stub("herdr", 'printf "{}\\n"')
        completed, result = self.result("detect", env=self.base_env | {
            "HERDR_ENV": "1",
            "HERDR_WORKSPACE_ID": "w1",
            "HERDR_TAB_ID": "t1",
            "HERDR_PANE_ID": "p1",
        })
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertTrue(result["ok"])

    def test_tui_truthy_environment_marker_wins_over_desktop_signals(self) -> None:
        self.stub("herdr", 'printf "{}\\n"')
        self.stub_desktop( "exit 0")
        self.stub("hc", 'test "$1" = server && test "$2" = status')

        adapters = (
            CLI,
            ROOT / "skills" / "kp-issue" / "lib" / "host-runtime",
        )
        for adapter in adapters:
            with self.subTest(adapter=adapter):
                completed = subprocess.run(
                    [str(adapter), "detect"],
                    text=True,
                    capture_output=True,
                    env=self.base_env | {
                        "HERDR_ENV": "true",
                        "HERDR_WORKSPACE_ID": "w1",
                        "HERDR_TAB_ID": "t1",
                        "HERDR_PANE_ID": "p1",
                    },
                    check=False,
                )
                result = json.loads(completed.stdout)
                self.assertEqual(completed.returncode, 0)
                self.assertEqual(result["runtime"], "herdr-tui")
                self.assertTrue(result["ok"])

    def test_tui_signal_without_herdr_is_an_actionable_error(self) -> None:
        completed, result = self.result("detect", env=self.base_env | {
            "HERDR_ENV": "1",
            "HERDR_WORKSPACE_ID": "w1",
            "HERDR_TAB_ID": "t1",
            "HERDR_PANE_ID": "p1",
        })
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")
        self.assertIn("HERDR_ENV is set", result["error"]["message"])

    def test_detects_desktop_only_inside_herdr_terminal_session(self) -> None:
        self.stub_desktop( 'exit 0')
        self.stub("hc", 'test "$1" = server && test "$2" = status')
        env = self.base_env | {
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        }
        completed, result = self.result("detect", env=env)
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-desktop")

    def test_installed_desktop_outside_session_returns_unknown(self) -> None:
        self.stub_desktop( 'exit 0')
        self.stub("hc", 'test "$1" = server && test "$2" = status')
        completed, result = self.result("detect", env=self.base_env | {
            "TERM_PROGRAM": "",
            "TERN_PANE": "",
            "TERN_EXE": "",
        })
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_detects_tern_session(self) -> None:
        completed, result = self.result("detect", env=self.base_env | {
            "TERM_PROGRAM": "tern",
            "TERN_PANE": "pane-1",
            "TERN_EXE": "/usr/local/bin/tern",
        })
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")

    def test_incomplete_herdr_tui_markers_return_unknown(self) -> None:
        completed, result = self.result("detect", env=self.base_env | {
            "HERDR_ENV": "1",
            "HERDR_WORKSPACE_ID": "",
            "HERDR_TAB_ID": "",
            "HERDR_PANE_ID": "",
        })
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_tern_session_wins_over_desktop_probe(self) -> None:
        self.stub_desktop( 'exit 0')
        self.stub("hc", 'exit 7')
        completed, result = self.result("detect", env=self.base_env | {
            "TERM_PROGRAM": "tern",
            "TERN_PANE": "pane-1",
            "TERN_EXE": "/usr/local/bin/tern",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        })
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")

    def test_incomplete_tern_session_returns_unknown(self) -> None:
        completed, result = self.result("detect", env=self.base_env | {
            "TERM_PROGRAM": "tern",
            "TERN_PANE": "pane-1",
            "TERN_EXE": "",
        })
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_tui_session_marker_wins_over_desktop_probe(self) -> None:
        self.stub("herdr", 'printf "{}\\n"')
        self.stub_desktop( 'exit 0')
        self.stub("hc", 'test "$1" = server && test "$2" = status')
        completed, result = self.result("detect", env=self.base_env | {
            "HERDR_ENV": "1",
            "HERDR_WORKSPACE_ID": "w1",
            "HERDR_TAB_ID": "t1",
            "HERDR_PANE_ID": "p1",
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        })
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")

    def test_desktop_with_unreachable_core_is_an_actionable_error(self) -> None:
        self.stub_desktop( 'exit 0')
        self.stub("hc", 'exit 7')
        env = self.base_env | {
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        }
        completed, result = self.result("detect", env=env)
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")
        self.assertIn("hc", result["error"]["message"])

    def test_desktop_with_missing_hc_is_an_actionable_error(self) -> None:
        self.stub_desktop( 'exit 0')
        env = self.base_env | {
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        }
        completed, result = self.result("detect", env=env)
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_invoking_shell_environment_never_leaks_into_detection(self) -> None:
        # A polluted caller environment must not flip the outcome either way.
        polluted = self.base_env | {"HERDR_ENV": "1"}
        completed, result = self.result("detect", env=polluted)
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    # ------------------------------------------------------------------
    # Worktree lifecycle (desktop / tern): real git ops on a fixture repo
    # ------------------------------------------------------------------

    def test_outside_worktree_lifecycle_creates_isolated_issue_worktree(self) -> None:
        repo = self.fixture_repo()
        _, created = self.result(
            "worktree-create", "--issue", "ASK-5", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(created["ok"])
        expected = self.worktree_root / repo.name / "ASK-5"
        self.assertEqual(Path(created["data"]["worktree_path"]).resolve(), expected.resolve())
        self.assertTrue(expected.is_dir())
        branch = subprocess.run(
            ["git", "-C", str(expected), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-5")
        _, lookup = self.result(
            "worktree-lookup", "--issue", "ASK-5", "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(lookup["ok"])
        self.assertEqual(Path(lookup["data"]["worktree_path"]).resolve(), expected.resolve())
        self.assertIsNone(lookup["data"]["workspace_id"])
        _, removed = self.result(
            "worktree-remove", "--issue", "ASK-5", "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(removed["ok"])
        self.assertFalse(expected.exists())
        branches = subprocess.run(
            ["git", "-C", str(repo), "branch", "--list", "ASK-5"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branches, "")

    def test_outside_worktree_remove_force_handles_dirty_worktree(self) -> None:
        repo = self.fixture_repo()
        _, created = self.result(
            "worktree-create", "--issue", "ASK-9", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(created["ok"])
        dirty = Path(created["data"]["worktree_path"]) / "uncommitted.txt"
        dirty.write_text("uncommitted\n")
        completed, removed = self.result(
            "worktree-remove", "--issue", "ASK-9", "--force", "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(removed["ok"])
        self.assertEqual(completed.returncode, 0)
        self.assertFalse(Path(created["data"]["worktree_path"]).exists())

    def test_worktree_lookup_without_worktree_fails(self) -> None:
        repo = self.fixture_repo()
        completed, result = self.result(
            "worktree-lookup", "--issue", "NOPE-1", "--repo", str(repo), cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_NOT_FOUND")

    # ------------------------------------------------------------------
    # Worktree ops under herdr-tui: exact commands, stubbed herdr
    # ------------------------------------------------------------------

    def tui_parent_stub(self, repo: Path, create_response: str, log: Path) -> str:
        """herdr stub body: parent repo workspace lookup + worktree create/open.

        `create_response` uses doubled JSON braces; all placeholders are
        substituted literally.
        """
        return '''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"wpar","worktree":{{"checkout_path":"{repo}","repo_root":"{repo}","is_linked_worktree":false}}}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "worktree create" || test "$1 $2" = "worktree open"; then
  printf '{create_response}\\n'
  exit 0
fi
exit 1'''.replace("{log}", str(log)).replace("{repo}", str(repo)).replace("{create_response}", create_response).replace("{{", "{").replace("}}", "}")

    def test_tui_worktree_create_uses_no_focus_and_issue_key_naming(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        repo = self.fixture_repo()
        self.stub("herdr", self.tui_parent_stub(repo, '{{"result":{{"workspace":{{"workspace_id":"w9"}}}}}}', log))
        _, created = self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertTrue(created["ok"], created)
        self.assertEqual(created["data"]["workspace_id"], "w9")
        self.assertEqual(created["data"]["parent_workspace_id"], "wpar")
        expected = self.worktree_root / repo.name / "KP-7"
        self.assertEqual(Path(created["data"]["worktree_path"]), expected)
        calls = log.read_text()
        self.assertIn("worktree create --workspace wpar --branch KP-7 --base main --label KP-7", calls)
        self.assertIn("--no-focus", calls)
        self.assertIn(str(expected), calls)

    def test_tui_worktree_create_focus_true_omits_no_focus_flag(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        repo = self.fixture_repo()
        self.stub("herdr", self.tui_parent_stub(repo, '{{"result":{{"workspace":{{"workspace_id":"w9"}}}}}}', log))
        _, created = self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), "--focus", "true",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertTrue(created["ok"])
        self.assertNotIn("--no-focus", log.read_text())

    def test_tui_worktree_create_requires_the_parent_repo_workspace(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        repo = self.fixture_repo()
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"other","worktree":{{"checkout_path":"/unrelated","repo_root":"/unrelated","is_linked_worktree":true}}}}]}}}}\\n'
  exit 0
fi
exit 1''')
        completed, result = self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "REPO_WORKSPACE_NOT_FOUND")
        self.assertIn("workspace list", log.read_text())
        self.assertNotIn("worktree create", log.read_text())

    def test_tui_worktree_create_fails_without_workspace_id_in_response(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        repo = self.fixture_repo()
        self.stub("herdr", self.tui_parent_stub(repo, '{{"result":{{"workspace":{{}}}}}}', log))
        completed, result = self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_CREATE_FAILED")
        self.assertIn("no workspace id", result["error"]["message"])

    def test_tui_worktree_create_opens_an_existing_checkout_under_the_parent(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        repo = self.fixture_repo()
        _, made = self.result(
            "worktree-create", "--issue", "KP-8", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(made["ok"])
        self.stub("herdr", self.tui_parent_stub(repo, '{{"result":{{"workspace":{{"workspace_id":"w9"}}}}}}', log))
        _, opened = self.result(
            "worktree-create", "--issue", "KP-8", "--base", "main",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertTrue(opened["ok"], opened)
        self.assertEqual(opened["data"]["workspace_id"], "w9")
        calls = log.read_text()
        self.assertIn("worktree open --workspace wpar", calls)
        self.assertNotIn("worktree create", calls)
        self.assertIn("--no-focus", calls)

    def test_tui_worktree_create_failure_without_repo_name(self) -> None:
        self.stub("herdr", 'exit 0')
        workdir = Path(self.temp.name) / "not-a-repo"
        workdir.mkdir()
        completed, result = self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(workdir),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_CREATE_FAILED")

    def test_tui_worktree_lookup_matches_workspace_by_path(self) -> None:
        repo = self.fixture_repo()
        self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        wt_path = os.path.realpath(self.worktree_root / repo.name / "KP-7")
        self.stub(
            "herdr",
            f'''if test "$1 $2" = "workspace list"; then
  printf \'{{"workspace_id":"w1","worktree":{{"checkout_path":"/decoy/other"}}}}\\n\'
  printf \'{{"workspace_id":"w2","worktree":{{"checkout_path":"{wt_path}"}}}}\\n\'
  exit 0
fi
exit 1''',
        )
        _, lookup = self.result(
            "worktree-lookup", "--issue", "KP-7", "--repo", str(repo),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertTrue(lookup["ok"])
        self.assertEqual(lookup["data"]["workspace_id"], "w2")

    def test_tern_workspace_lookup_is_refused(self) -> None:
        repo = self.fixture_repo()
        completed, lookup = self.result(
            "workspace-lookup", "--issue", "ASK-16", cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(lookup["runtime"], "tern")
        self.assertEqual(lookup["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_tern_workspace_close_is_refused(self) -> None:
        completed, result = self.result("workspace-close", "--issue", "ASK-16")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_tui_workspace_lookup_reports_found_identity(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-16"
        self.stub(
            "herdr",
            f'''if test "$1 $2" = "workspace list"; then
  printf '{{"workspace_id":"ask16","worktree":{{"checkout_path":"{stale_path}"}}}}\\n'
  exit 0
fi
exit 1''',
        )
        completed, lookup = self.result(
            "workspace-lookup", "--issue", "ASK-16", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(lookup["data"]["state"], "found")
        self.assertEqual(lookup["data"]["workspace_id"], "ask16")

    def test_tui_workspace_lookup_reports_found_identity_in_nested_result(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-16"
        self.stub(
            "herdr",
            f'''if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"ask16","worktree":{{"checkout_path":"{stale_path}"}}}}]}}}}\\n'
  exit 0
fi
exit 1''',
        )
        completed, lookup = self.result(
            "workspace-lookup", "--issue", "ASK-16", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(lookup["data"]["state"], "found")
        self.assertEqual(lookup["data"]["workspace_id"], "ask16")

    def test_tui_workspace_lookup_reports_not_found_without_closing(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-16"
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '[]\\n'
  exit 0
fi
exit 1''',
        )
        completed, lookup = self.result(
            "workspace-lookup", "--issue", "ASK-16", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(lookup["data"]["state"], "not_found")
        self.assertNotIn("workspace close", log.read_text())

    def test_tui_workspace_close_uses_explicit_lookup_identity(self) -> None:
        repo = self.fixture_repo()
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2 $3" = "workspace close ask16"; then exit 0; fi
exit 1''',
        )
        completed, closed = self.result(
            "workspace-close", "--issue", "ASK-16", "--workspace-id", "ask16",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(closed["data"]["closed"], 1)
        self.assertEqual(closed["data"]["workspace_id"], "ask16")
        self.assertEqual(log.read_text().strip(), "workspace close ask16")

    def test_tui_workspace_close_removes_stale_issue_workspace_by_worktree_path(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-8"
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"workspace_id":"other","worktree":{{"checkout_path":"/unrelated"}}}}\\n'
  printf '{{"workspace_id":"ask8","worktree":{{"checkout_path":"{stale_path}"}}}}\\n'
  exit 0
fi
if test "$1 $2 $3" = "workspace close ask8"; then exit 0; fi
exit 1''',
        )
        completed, closed = self.result(
            "workspace-close", "--issue", "ASK-8", "--workspace-id", "ask8",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(closed["data"]["closed"], 1)
        self.assertEqual(closed["data"]["workspace_id"], "ask8")
        self.assertIn("workspace close ask8", log.read_text())

    def test_tui_worktree_lookup_accepts_top_level_workspace_list(self) -> None:
        repo = self.fixture_repo()
        self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        wt_path = os.path.realpath(self.worktree_root / repo.name / "KP-7")
        self.stub(
            "herdr",
            f'''if test "$1 $2" = "workspace list"; then
  printf '[{{"workspace_id":"w2","worktree":{{"checkout_path":"{wt_path}"}}}}]\\n'
  exit 0
fi
exit 1''',
        )
        _, lookup = self.result(
            "worktree-lookup", "--issue", "KP-7", "--repo", str(repo),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertTrue(lookup["ok"])
        self.assertEqual(lookup["data"]["workspace_id"], "w2")

    def test_tui_workspace_close_does_not_match_embedded_metadata(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-10"
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"metadata":{{"workspace_id":"embedded","worktree":{{"checkout_path":"{stale_path}"}}}},"workspaces":[]}}\\n'
  exit 0
fi
exit 1''',
        )
        completed, closed = self.result(
            "workspace-lookup", "--issue", "ASK-10", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(closed["data"]["state"], "not_found")
        self.assertNotIn("workspace close", log.read_text())

    def test_tui_workspace_close_returns_absent_for_valid_nonmatching_list(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-10"
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '[{{"workspace_id":"other","worktree":{{"checkout_path":"/unrelated"}}}}]\\n'
  exit 0
fi
exit 1''',
        )
        completed, closed = self.result(
            "workspace-lookup", "--issue", "ASK-10", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(closed["data"]["state"], "not_found")
        self.assertNotIn("workspace close", log.read_text())

    def test_tui_worktree_lookup_list_failure_is_not_reported_as_absent(self) -> None:
        repo = self.fixture_repo()
        self.result(
            "worktree-create", "--issue", "KP-7", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        self.stub(
            "herdr",
            '''if test "$1 $2" = "workspace list"; then
  printf 'Herdr unavailable\\n' >&2
  exit 7
fi
exit 1''',
        )
        completed, result = self.result(
            "worktree-lookup", "--issue", "KP-7", "--repo", str(repo),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "WORKSPACE_LIST_FAILED")

    def test_tui_workspace_list_failure_is_not_reported_as_absent(self) -> None:
        repo = self.fixture_repo()
        stale_path = self.worktree_root / repo.name / "ASK-10"
        log = Path(self.temp.name) / "herdr.log"
        self.stub(
            "herdr",
            f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf 'Herdr unavailable\\n' >&2
  exit 7
fi
exit 1''',
        )
        completed, result = self.result(
            "workspace-lookup", "--issue", "ASK-10", "--worktree-path", str(stale_path),
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertFalse(result["ok"])
        self.assertNotEqual(result["error"]["code"], "WORKSPACE_NOT_FOUND")
        self.assertNotIn("workspace close", log.read_text())

    def test_tui_worktree_remove_is_refused(self) -> None:
        self.stub("herdr", 'exit 0')
        completed, result = self.result(
            "worktree-remove", "--issue", "KP-7",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_tern_agent_launch_is_refused_without_running_a_host_command(self) -> None:
        completed, result = self.result("agent-start", "--issue", "ASK-3", "--args", "pi")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

        completed, result = self.result("agent-prompt", "--issue", "ASK-3", "--text", "hello")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_tui_agent_start_rejects_missing_workspace_before_host_command(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'printf "%s\\n" "$*" >> "{log}"')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3",
            env=self.base_env | {"HERDR_ENV": "1"},
        )

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("--workspace", result["error"]["message"])
        self.assertIn("--args", result["error"]["message"])
        self.assertFalse(log.exists(), "validation must not invoke herdr")

    def test_desktop_agent_start_rejects_missing_args_before_host_command(self) -> None:
        log = Path(self.temp.name) / "hc.log"
        self.stub_desktop( "exit 0")
        self.stub("hc", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "server status"; then exit 0; fi
exit 1''')

        completed, result = self.result("agent-start", "--issue", "ASK-3")

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("--args", result["error"]["message"])
        self.assertEqual(log.read_text().splitlines(), ["server status"])

    def test_tui_agent_start_reports_redacted_host_failure_diagnostic(self) -> None:
        self.stub("herdr", '''if test "$1 $2" = "pane list"; then
  printf '{"result":{"panes":[{"pane_id":"w1:p2"}]}}\\n'
  exit 0
fi
if test "$1 $2" = "agent start"; then
  printf 'API_TOKEN=private-value\\nAuthorization: Bearer private-bearer\\n{"api_key":"private-json"}\\nAPI key: exposed-value\\nlaunch denied\\n' >&2
  exit 7
fi
exit 1''')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"},
        )

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
        self.assertIn("launch denied", result["error"]["message"])
        self.assertIn("[REDACTED SENSITIVE DIAGNOSTIC]", result["error"]["message"])
        self.assertNotIn("private-value", result["error"]["message"])
        self.assertNotIn("private-bearer", result["error"]["message"])
        self.assertNotIn("private-json", result["error"]["message"])
        self.assertNotIn("exposed-value", result["error"]["message"])

    def test_desktop_agent_start_reports_redacted_host_failure_diagnostic(self) -> None:
        self.stub_desktop( "exit 0")
        self.stub("hc", '''if test "$1 $2" = "server status"; then exit 0; fi
if test "$1" = "run"; then
  printf 'API key: leaked-desktop-key\\nlaunch denied\\n' >&2
  exit 7
fi
exit 1''')

        completed, result = self.result("agent-start", "--issue", "ASK-3", "--args", "pi")

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
        self.assertIn("launch denied", result["error"]["message"])
        self.assertNotIn("leaked-desktop-key", result["error"]["message"])

    def test_desktop_agent_start_bounds_failure_diagnostic(self) -> None:
        self.stub_desktop( "exit 0")
        self.stub("hc", '''if test "$1 $2" = "server status"; then exit 0; fi
if test "$1" = "run"; then
  printf '%*s' 1000 '' | tr ' ' x >&2
  exit 7
fi
exit 1''')

        completed, result = self.result("agent-start", "--issue", "ASK-3", "--args", "pi")

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
        self.assertLessEqual(len(result["error"]["message"]), 600)
        self.assertIn("[truncated]", result["error"]["message"])

    def test_tui_agent_start_reuses_idle_pi_agent_in_target_workspace(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "agent list"; then
  printf '{{"result":{{"agents":[{{"agent":"pi","agent_status":"idle","pane_id":"w1:p2","workspace_id":"w1","cwd":"/work/ASK-3","agent_session":{{"value":"session-1"}}}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p2"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start"; then exit 0; fi
exit 1''')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(self.fixture_repo()),
        )

        self.assertEqual(completed.returncode, 0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["data"]["strategy"], "reuse")
        self.assertEqual(result["data"]["instance_id"], "w1:p2")
        self.assertEqual(result["data"]["pane_id"], "w1:p2")
        self.assertEqual(result["data"]["agent_session"], "session-1")
        self.assertTrue(result["data"]["reused"])
        self.assertNotIn("agent start", log.read_text())

    def test_tui_agent_start_creates_fallback_pane_when_target_is_busy(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "agent list"; then printf '{{"result":{{"agents":[]}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p2","cwd":"/work/ASK-3"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane split"; then printf '{{"result":{{"pane":{{"pane_id":"w1:p3"}}}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start"; then
  case "$*" in
    *"--pane w1:p2"*) printf 'agent_pane_busy: w1:p2 is not an available shell\\n' >&2; exit 7 ;;
    *"--pane w1:p3"*) exit 0 ;;
  esac
  exit 1
fi
exit 1''')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(self.fixture_repo()),
        )

        self.assertEqual(completed.returncode, 0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["data"]["strategy"], "fallback")
        self.assertEqual(result["data"]["pane_id"], "w1:p3")
        self.assertEqual(result["data"]["original_pane_id"], "w1:p2")
        self.assertEqual(result["data"]["instance_id"], "w1:p3")
        calls = log.read_text()
        self.assertIn("pane split --pane w1:p2 --direction right --no-focus --cwd /work/ASK-3", calls)
        self.assertEqual(calls.count("agent start issue-ask-3 --kind pi"), 2)

    def test_tui_agent_start_reports_reuse_and_fallback_failures(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "agent list"; then exit 7; fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p2"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane split"; then printf 'cannot split workspace\\n' >&2; exit 9; fi
if test "$1 $2" = "agent start"; then printf 'agent_pane_busy: w1:p2 is not an available shell\\n' >&2; exit 7; fi
exit 1''')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"},
        )

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
        self.assertIn("reuse unavailable", result["error"]["message"])
        self.assertIn("busy", result["error"]["message"])
        self.assertIn("fallback pane split failed", result["error"]["message"])
        self.assertIn("cannot split workspace", result["error"]["message"])
        self.assertEqual(log.read_text().count("agent start issue-ask-3 --kind pi"), 1)

    def test_tui_agent_start_does_not_split_for_a_non_busy_launch_failure(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "agent list"; then printf '{{"result":{{"agents":[]}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p2"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start"; then printf 'launch denied\\n' >&2; exit 7; fi
exit 1''')

        completed, result = self.result(
            "agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"},
        )

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
        self.assertIn("launch denied", result["error"]["message"])
        self.assertNotIn("pane split", log.read_text())

    def test_desktop_agent_lifecycle_uses_labeled_hc_terminal(self) -> None:
        log = Path(self.temp.name) / "hc.log"
        self.stub_desktop( 'exit 0')
        self.stub("hc", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1" = server; then exit 0; fi
if test "$1" = run; then printf '{{"address":"t7"}}\\n'; exit 0; fi
if test "$1" = ls; then printf '{{"terminals":[{{"address":"t7"}}]}}\\n'; exit 0; fi
if test "$1" = send || test "$1" = kill; then exit 0; fi
exit 1''')
        _, started = self.result("agent-start", "--issue", "ASK-3", "--args", "pi -a /approval-mode act")
        self.assertTrue(started["ok"])
        self.assertEqual(started["data"]["terminal"], "t7")
        _, prompted = self.result("agent-prompt", "--issue", "ASK-3", "--text", "/kp-issue start ASK-3")
        self.assertTrue(prompted["ok"])
        _, lookup = self.result("workspace-lookup", "--issue", "ASK-3")
        self.assertEqual(lookup["data"]["state"], "found")
        _, closed = self.result("workspace-close", "--issue", "ASK-3", "--terminal", "t7")
        self.assertTrue(closed["ok"])
        calls = log.read_text()
        self.assertIn("run --bg --keep --label herdr.issue=ASK-3", calls)
        self.assertIn("send t7 /kp-issue start ASK-3", calls)
        self.assertIn("kill t7", calls)

    def test_tui_agent_lifecycle_uses_structured_pane_and_agent_commands(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p2"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start" || test "$1 $2" = "agent prompt" || test "$1 $2" = "workspace close"; then printf '{{"result":{{}}}}\\n'; exit 0; fi
exit 1''')
        env = self.base_env | {"HERDR_ENV": "1"}
        _, started = self.result("agent-start", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi", env=env)
        self.assertTrue(started["ok"])
        _, prompted = self.result("agent-prompt", "--issue", "ASK-3", "--text", "start", env=env)
        self.assertTrue(prompted["ok"])
        calls = log.read_text()
        self.assertIn("pane list --workspace w1", calls)
        self.assertIn("agent start issue-ask-3 --kind pi --pane w1:p2", calls)
        self.assertIn("agent prompt issue-ask-3 start", calls)

    def test_each_issue_script_delegates_to_the_shared_runtime_boundary(self) -> None:
        script = (ROOT / "skills" / "kp-issue" / "scripts" / "script.sh").read_text()
        self.assertIn("host-runtime.sh", script, "kp-issue")
        self.assertNotIn("function wt-switch()", script, "kp-issue")

    def test_no_skill_md_references_removed_host_functions(self) -> None:
        import re
        removed = re.compile(r"wt-switch|ws-id|wt-del|start-issue|herdr-workspace\.sh")
        for skill_file in (ROOT / "skills").glob("*/SKILL.md"):
            with self.subTest(skill=skill_file.parent.name):
                self.assertIsNone(removed.search(skill_file.read_text()), skill_file.parent.name)

    def test_every_result_is_a_single_normalized_json_envelope(self) -> None:
        completed = self.run_cli("agent-prompt", "--issue", "ASK-3", "--text", "hello")
        self.assertEqual(len(completed.stdout.splitlines()), 1)
        result = json.loads(completed.stdout)
        self.assertEqual(set(result), {"ok", "runtime", "op", "error"})
        self.assertEqual(set(result["error"]), {"code", "message"})

    # ------------------------------------------------------------------
    # Planning context classification and launch reuse control
    # ------------------------------------------------------------------

    def planning_fixture(self) -> tuple[Path, Path]:
        """Fixture repo plus a real ASK-3 worktree, created through the CLI."""
        repo = self.fixture_repo()
        _, created = self.result(
            "worktree-create", "--issue", "ASK-3", "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        assert created["ok"], created
        return repo, Path(created["data"]["worktree_path"]).resolve()

    def stub_tui_agents(self, agents_json: str, log: Path | None = None) -> None:
        tail = f'printf \'%s\\n\' "$*" >> "{log}"\n' if log else ""
        self.stub("herdr", f'''{tail}if test "$1 $2" = "agent list"; then
  printf '{agents_json}\\n'
  exit 0
fi
exit 1''')

    def test_tui_planning_context_is_current_for_matching_pane_and_workspace(self) -> None:
        repo, wt = self.planning_fixture()
        self.stub_tui_agents('{"result":{"agents":[{"agent":"pi","agent_status":"idle","pane_id":"wFS:p1","workspace_id":"wFS"}]}}')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo), "--workspace", "wFS",
            env=self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"},
            cwd=str(wt),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["data"]["context"], "current")
        self.assertEqual(result["data"]["worktree_path"], str(wt))
        self.assertEqual(result["data"]["workspace_id"], "wFS")
        self.assertEqual(result["data"]["caller_pane_id"], "wFS:p1")
        self.assertIn("reason", result["data"])

    def test_tui_planning_context_is_external_from_the_main_checkout(self) -> None:
        repo, wt = self.planning_fixture()
        self.stub_tui_agents('{"result":{"agents":[]}}')
        for cwd in (str(repo), self.temp.name):
            with self.subTest(cwd=cwd):
                completed, result = self.result(
                    "planning-context", "--issue", "ASK-3", "--repo", str(repo), "--workspace", "wFS",
                    env=self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"},
                    cwd=cwd,
                )
                self.assertEqual(completed.returncode, 0)
                self.assertEqual(result["data"]["context"], "external")

    def test_tui_planning_context_is_external_for_a_foreign_repository(self) -> None:
        _, wt = self.planning_fixture()
        other = self.fixture_repo("other-repo")
        self.stub_tui_agents('{"result":{"agents":[]}}')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(other), "--workspace", "wFS",
            env=self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"},
            cwd=str(wt),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_NOT_FOUND")

    def test_tui_planning_context_requires_pane_marker(self) -> None:
        repo, wt = self.planning_fixture()
        env = self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": ""}
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo), "--workspace", "wFS",
            env=env, cwd=str(wt),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_tui_planning_context_is_unknown_when_pane_maps_to_another_workspace(self) -> None:
        repo, wt = self.planning_fixture()
        self.stub_tui_agents('{"result":{"agents":[{"agent":"pi","agent_status":"idle","pane_id":"wFS:p1","workspace_id":"other"}]}}')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo), "--workspace", "wFS",
            env=self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"},
            cwd=str(wt),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["data"]["context"], "unknown")
        self.assertIn("not confirmed", result["data"]["reason"])

    def test_tui_planning_context_requires_workspace(self) -> None:
        repo, _ = self.planning_fixture()
        self.stub("herdr", "exit 0")
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo),
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("--workspace", result["error"]["message"])

    def test_planning_context_requires_issue_and_repo(self) -> None:
        completed, result = self.result("planning-context", "--issue", "ASK-3")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("--repo", result["error"]["message"])

    def test_desktop_planning_context_is_unknown_in_matching_checkout(self) -> None:
        repo, wt = self.planning_fixture()
        self.stub_desktop( "exit 0")
        self.stub("hc", 'test "$1 $2" = "server status"; exit $?')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo),
            env=self.base_env, cwd=str(wt),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-desktop")
        self.assertEqual(result["data"]["context"], "unknown")
        self.assertIn("no proven caller identity", result["data"]["reason"])

    def test_desktop_planning_context_is_external_from_the_main_checkout(self) -> None:
        repo, _ = self.planning_fixture()
        self.stub_desktop( "exit 0")
        self.stub("hc", 'test "$1 $2" = "server status"; exit $?')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo),
            env=self.base_env, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["data"]["context"], "external")

    def test_tern_planning_context_is_current_from_issue_worktree(self) -> None:
        repo, wt = self.planning_fixture()
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo),
            env=self.base_env, cwd=str(wt),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["data"]["context"], "current")
        self.assertEqual(result["data"]["worktree_path"], str(wt))

    def test_tern_planning_context_is_external_from_main_checkout(self) -> None:
        repo, _ = self.planning_fixture()
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo),
            env=self.base_env, cwd=str(repo),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["data"]["context"], "external")

    def test_tui_planning_context_reports_failed_agent_list(self) -> None:
        repo, wt = self.planning_fixture()
        self.stub("herdr", '''if test "$1 $2" = "agent list"; then
  printf 'Herdr unavailable\\n' >&2
  exit 7
fi
exit 1''')
        completed, result = self.result(
            "planning-context", "--issue", "ASK-3", "--repo", str(repo), "--workspace", "wFS",
            env=self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"},
            cwd=str(wt),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "AGENT_LIST_FAILED")
        self.assertIn("Herdr unavailable", result["error"]["message"])

    def test_tui_agent_start_with_no_reuse_launches_fresh_despite_idle_agent(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "agent list"; then
  printf '{{"result":{{"agents":[{{"agent":"pi","agent_status":"idle","pane_id":"w1:p2","workspace_id":"w1"}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p9"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start"; then exit 0; fi
exit 1''')
        completed, result = self.result(
            "agent-start", "--no-reuse", "--issue", "ASK-3", "--workspace", "w1", "--args", "pi",
            env=self.base_env | {"HERDR_ENV": "1"}, cwd=str(self.fixture_repo()),
        )
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(result["data"]["strategy"], "launch")
        self.assertEqual(result["data"]["pane_id"], "w1:p9")
        self.assertFalse(result["data"]["reused"])

    def test_vendored_adapters_define_diagnostics_and_redact_launch_failures(self) -> None:
        for skill in ("kp-issue",):
            adapter = ROOT / "skills" / skill / "lib" / "host-runtime"
            with self.subTest(skill=skill):
                self.assertIn(
                    "hr_diagnostic() {",
                    (ROOT / "skills" / skill / "lib" / "host-runtime.sh").read_text(),
                    f"{skill} must define hr_diagnostic",
                )
                self.stub_desktop( "exit 0")
                self.stub("hc", '''if test "$1 $2" = "server status"; then exit 0; fi
if test "$1" = "run"; then
  printf 'API_TOKEN=vendored-secret\\nlaunch denied\\n' >&2
  exit 7
fi
exit 1''')
                completed = subprocess.run(
                    ["bash", str(adapter), "agent-start", "--issue", "ASK-3", "--args", "pi"],
                    text=True, capture_output=True,
                    env=self.base_env, check=False,
                )
                result = json.loads(completed.stdout)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(result["error"]["code"], "AGENT_START_FAILED")
                self.assertIn("launch denied", result["error"]["message"])
                self.assertNotIn("vendored-secret", result["error"]["message"])

    # ------------------------------------------------------------------
    # worktree-rename contract (ASK-30)
    # ------------------------------------------------------------------

    def rename_fixture(self, old_key: str = "ASK-7", new_key: str = "ASK-28") -> tuple[Path, Path, Path, Path]:
        """Fixture repo plus a real worktree on ``old_key``, created via CLI."""
        repo = self.fixture_repo()
        _, created = self.result(
            "worktree-create", "--issue", old_key, "--base", "main",
            "--repo", str(repo), cwd=str(repo),
        )
        assert created["ok"], created
        old_path = Path(os.path.realpath(created["data"]["worktree_path"]))
        new_path = old_path.parent / new_key
        root = Path(os.path.realpath(repo))
        return repo, old_path, new_path, root

    def log_git(self, log: Path, prelude: str = "") -> None:
        """Wrap git so adapter git calls land in the shared call log."""
        real_git = shutil.which("git")
        assert real_git, "git must be available to run contract tests"
        self.stub("git", f'''printf "git %s\\n" "$*" >> "{log}"
{prelude}
exec "{real_git}" "$@"''')

    def rename_tui_stub(
        self,
        log: Path,
        repo: Path,
        old_path: Path,
        *,
        old_workspace: str | None = "wold",
        parent_workspace: str | None = "wpar",
        panes: tuple[str, ...] = ("wold:p1", "wold:p2"),
        new_workspace: str = "wnew",
        stub_tab: str | None = "wnew:t1",
        prelude: str = "",
    ) -> None:
        """Herdr stub for the worktree-rename command sequence and call log."""
        workspaces = []
        if parent_workspace:
            workspaces.append({
                "workspace_id": parent_workspace,
                "worktree": {
                    "checkout_path": str(repo),
                    "repo_root": str(repo),
                    "is_linked_worktree": False,
                },
            })
        if old_workspace:
            workspaces.append({
                "workspace_id": old_workspace,
                "worktree": {"checkout_path": str(old_path), "is_linked_worktree": True},
            })
        workspace_list = json.dumps({"result": {"workspaces": workspaces}})
        pane_list = json.dumps({"result": {"panes": [{"pane_id": pane} for pane in panes]}})
        open_response = json.dumps({"result": {"workspace": {"workspace_id": new_workspace}}})
        workspace_get = {"result": {"workspace": {"workspace_id": new_workspace}}}
        if stub_tab:
            workspace_get["result"]["workspace"]["active_tab_id"] = stub_tab
        workspace_get_json = json.dumps(workspace_get)
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
{prelude}
if test "$1 $2" = "workspace list"; then
  printf '%s\\n' '{workspace_list}'
  exit 0
fi
if test "$1 $2" = "pane list"; then
  printf '%s\\n' '{pane_list}'
  exit 0
fi
if test "$1 $2" = "worktree open"; then
  printf '%s\\n' '{open_response}'
  exit 0
fi
if test "$1 $2" = "workspace get"; then
  printf '%s\\n' '{workspace_get_json}'
  exit 0
fi
if test "$1 $2" = "pane move" || test "$1 $2" = "tab close" || test "$1 $2" = "workspace close"; then
  exit 0
fi
exit 1''')

    def rename_calls(self, log: Path) -> list[str]:
        """Mutating git/host calls from the shared log, in call order."""
        if not log.exists():
            return []
        return [
            line for line in log.read_text().splitlines()
            if not line.endswith("--git-common-dir")
            and not line.endswith("worktree list --porcelain")
        ]

    def test_tui_worktree_rename_moves_branch_worktree_panes_and_closes_stub(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, root = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "worktree-rename",
            "data": {
                "worktree_path": str(new_path),
                "branch": "ASK-28",
                "previous_worktree_path": str(old_path),
                "previous_branch": "ASK-7",
                "workspace_id": "wnew",
                "previous_workspace_id": "wold",
                "parent_workspace_id": "wpar",
                "panes_moved": 2,
                "stub_tab_closed": True,
                "host_relink": "done",
            },
        })
        self.assertEqual(self.rename_calls(log), [
            "workspace list",
            "pane list --workspace wold",
            f"git -C {root} branch -m ASK-7 ASK-28",
            f"git -C {root} worktree move {old_path} {new_path}",
            f"worktree open --workspace wpar --path {new_path} --label ASK-28 --no-focus",
            "workspace get wnew",
            "pane move wold:p1 --new-tab --workspace wnew",
            "pane move wold:p2 --new-tab --workspace wnew",
            "tab close wnew:t1",
            "workspace close wold",
        ])
        self.assertTrue(new_path.is_dir())
        self.assertFalse(old_path.exists())
        branch = subprocess.run(
            ["git", "-C", str(new_path), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-28")
        old_branches = subprocess.run(
            ["git", "-C", str(repo), "branch", "--list", "ASK-7"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(old_branches, "")
        worktrees = subprocess.run(
            ["git", "-C", str(repo), "worktree", "list", "--porcelain"],
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertIn(f"worktree {new_path}", worktrees)
        self.assertEqual(worktrees.count("branch refs/heads/ASK-28"), 1)

    def test_tui_worktree_rename_focus_true_omits_no_focus_flag(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), "--focus", "true",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertTrue(result["ok"])
        self.assertIn(
            f"worktree open --workspace wpar --path {new_path} --label ASK-28",
            self.rename_calls(log),
        )
        self.assertNotIn("--no-focus", log.read_text())

    def test_tui_worktree_rename_refuses_existing_destination_before_mutation(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, _ = self.rename_fixture()
        new_path.mkdir(parents=True)
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=destination-exists", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), [])
        branch = subprocess.run(
            ["git", "-C", str(old_path), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-7")
        new_branches = subprocess.run(
            ["git", "-C", str(repo), "branch", "--list", "ASK-28"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(new_branches, "")

    def test_tui_worktree_rename_requires_existing_worktree(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo = self.fixture_repo()
        self.log_git(log)
        self.stub("herdr", f'printf "%s\\n" "$*" >> "{log}"\nexit 1')
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertEqual(result["error"]["code"], "WORKTREE_NOT_FOUND")
        self.assertIn("no worktree on branch ASK-7", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), [])

    def test_tui_worktree_rename_requires_parent_repo_workspace(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path, parent_workspace=None)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "REPO_WORKSPACE_NOT_FOUND")
        self.assertIn("no Herdr workspace hosts repository", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), ["workspace list"])
        self.assertTrue(old_path.is_dir())
        self.assertFalse(new_path.exists())

    def test_tui_worktree_rename_reports_workspace_list_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "workspace list"; then
  printf 'workspace list denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKSPACE_LIST_FAILED")
        self.assertIn("workspace list denied", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), ["workspace list"])

    def test_tui_worktree_rename_reports_malformed_workspace_list(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "workspace list"; then
  printf 'not json\\n'
  exit 0
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKSPACE_LIST_PARSE_FAILED")
        self.assertIn("could not parse herdr workspace list output", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), ["workspace list"])

    def test_tui_worktree_rename_reports_git_branch_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, root = self.rename_fixture()
        self.log_git(log, prelude='''if test "$3" = "branch" && test "$4" = "-m"; then
  printf 'branch rename denied\\n' >&2
  exit 1
fi''')
        self.rename_tui_stub(log, repo, old_path)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=git-branch", result["error"]["message"])
        self.assertIn("branch rename denied", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), [
            "workspace list",
            "pane list --workspace wold",
            f"git -C {root} branch -m ASK-7 ASK-28",
        ])
        self.assertTrue(old_path.is_dir())
        self.assertFalse(new_path.exists())

    def test_tui_worktree_rename_reports_git_move_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, root = self.rename_fixture()
        self.log_git(log, prelude='''if test "$3" = "worktree" && test "$4" = "move"; then
  printf 'worktree move denied\\n' >&2
  exit 1
fi''')
        self.rename_tui_stub(log, repo, old_path)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=git-move", result["error"]["message"])
        self.assertIn("worktree move denied", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), [
            "workspace list",
            "pane list --workspace wold",
            f"git -C {root} branch -m ASK-7 ASK-28",
            f"git -C {root} worktree move {old_path} {new_path}",
        ])
        self.assertTrue(old_path.is_dir())
        self.assertFalse(new_path.exists())
        branch = subprocess.run(
            ["git", "-C", str(old_path), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-28")

    def test_tui_worktree_rename_reports_workspace_open_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "worktree open"; then
  printf 'worktree open denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=workspace-open", result["error"]["message"])
        self.assertIn("worktree open denied", result["error"]["message"])
        calls = self.rename_calls(log)
        self.assertEqual(
            calls[-1],
            f"worktree open --workspace wpar --path {new_path} --label ASK-28 --no-focus",
        )
        text = log.read_text()
        self.assertNotIn("pane move", text)
        self.assertNotIn("tab close", text)
        self.assertNotIn("workspace close", text)

    def test_tui_worktree_rename_reports_workspace_get_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "workspace get"; then
  printf 'workspace get denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=workspace-open", result["error"]["message"])
        self.assertIn("herdr workspace get wnew failed", result["error"]["message"])
        self.assertIn("workspace get denied", result["error"]["message"])
        text = log.read_text()
        self.assertNotIn("pane move", text)
        self.assertNotIn("tab close", text)
        self.assertNotIn("workspace close", text)

    def test_tui_worktree_rename_reports_pane_move_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "pane move" && test "$3" = "wold:p2"; then
  printf 'pane move denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=pane-move", result["error"]["message"])
        self.assertIn("wold:p2", result["error"]["message"])
        self.assertIn("pane move denied", result["error"]["message"])
        text = log.read_text()
        self.assertIn("pane move wold:p1 --new-tab --workspace wnew", text)
        self.assertIn("pane move wold:p2 --new-tab --workspace wnew", text)
        self.assertNotIn("tab close", text)
        self.assertNotIn("workspace close", text)

    def test_tui_worktree_rename_reports_stub_tab_close_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "tab close"; then
  printf 'tab close denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=stub-tab-close", result["error"]["message"])
        self.assertIn("wnew:t1", result["error"]["message"])
        self.assertIn("tab close denied", result["error"]["message"])
        self.assertNotIn("workspace close", log.read_text())

    def test_tui_worktree_rename_reports_old_workspace_close_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "workspace close"; then
  printf 'workspace close denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertEqual(result["error"]["code"], "CLOSE_FAILED")
        self.assertIn("stage=old-workspace-close", result["error"]["message"])
        self.assertIn("workspace close denied", result["error"]["message"])
        self.assertIn("tab close wnew:t1", log.read_text())

    def test_tui_worktree_rename_reports_pane_list_stage_failure(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "pane list"; then
  printf 'pane list denied\\n' >&2
  exit 7
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=pane-list", result["error"]["message"])
        self.assertIn("pane list denied", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), ["workspace list", "pane list --workspace wold"])

    def test_tui_worktree_rename_reports_malformed_pane_list(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(
            log, repo, old_path,
            prelude='''if test "$1 $2" = "pane list"; then
  printf 'not json\\n'
  exit 0
fi''',
        )
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=pane-list", result["error"]["message"])
        self.assertIn("could not parse herdr pane list output", result["error"]["message"])
        self.assertEqual(self.rename_calls(log), ["workspace list", "pane list --workspace wold"])

    def test_tui_worktree_rename_skips_stub_close_when_tab_not_determinable(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path, stub_tab=None)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertTrue(result["ok"])
        self.assertEqual(result["data"]["panes_moved"], 2)
        self.assertFalse(result["data"]["stub_tab_closed"])
        self.assertEqual(result["data"]["previous_workspace_id"], "wold")
        calls = self.rename_calls(log)
        self.assertIn("workspace get wnew", calls)
        self.assertNotIn("tab close", log.read_text())
        self.assertEqual(calls[-1], "workspace close wold")

    def test_tui_worktree_rename_allows_zero_panes(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, _, _ = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path, panes=())
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertTrue(result["ok"])
        self.assertEqual(result["data"]["panes_moved"], 0)
        self.assertFalse(result["data"]["stub_tab_closed"])
        self.assertEqual(result["data"]["previous_workspace_id"], "wold")
        calls = self.rename_calls(log)
        self.assertIn("pane list --workspace wold", calls)
        self.assertEqual(calls[-1], "workspace close wold")
        text = log.read_text()
        self.assertNotIn("pane move", text)
        self.assertNotIn("tab close", text)

    def test_tui_worktree_rename_allows_absent_old_workspace(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        repo, old_path, new_path, root = self.rename_fixture()
        self.log_git(log)
        self.rename_tui_stub(log, repo, old_path, old_workspace=None)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertTrue(result["ok"])
        self.assertIsNone(result["data"]["previous_workspace_id"])
        self.assertEqual(result["data"]["workspace_id"], "wnew")
        self.assertEqual(result["data"]["parent_workspace_id"], "wpar")
        self.assertEqual(result["data"]["panes_moved"], 0)
        self.assertFalse(result["data"]["stub_tab_closed"])
        self.assertEqual(self.rename_calls(log), [
            "workspace list",
            f"git -C {root} branch -m ASK-7 ASK-28",
            f"git -C {root} worktree move {old_path} {new_path}",
            f"worktree open --workspace wpar --path {new_path} --label ASK-28 --no-focus",
            "workspace get wnew",
        ])
        text = log.read_text()
        for forbidden in ("pane list", "pane move", "tab close", "workspace close"):
            self.assertNotIn(forbidden, text)

    def test_outside_worktree_rename_moves_branch_and_worktree_without_host(self) -> None:
        repo, old_path, new_path, _ = self.rename_fixture()
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env,
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "tern",
            "op": "worktree-rename",
            "data": {
                "worktree_path": str(new_path),
                "branch": "ASK-28",
                "previous_worktree_path": str(old_path),
                "previous_branch": "ASK-7",
                "workspace_id": None,
                "previous_workspace_id": None,
                "panes_moved": 0,
                "host_relink": "unsupported",
            },
        })
        self.assertTrue(new_path.is_dir())
        self.assertFalse(old_path.exists())
        branch = subprocess.run(
            ["git", "-C", str(new_path), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-28")
        old_branches = subprocess.run(
            ["git", "-C", str(repo), "branch", "--list", "ASK-7"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(old_branches, "")
        worktrees = subprocess.run(
            ["git", "-C", str(repo), "worktree", "list", "--porcelain"],
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertIn(f"worktree {new_path}", worktrees)
        self.assertEqual(worktrees.count("branch refs/heads/ASK-28"), 1)

    def test_outside_worktree_rename_requires_existing_worktree(self) -> None:
        repo = self.fixture_repo()
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env,
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "WORKTREE_NOT_FOUND")

    def test_outside_worktree_rename_refuses_existing_destination(self) -> None:
        repo, old_path, new_path, _ = self.rename_fixture()
        new_path.mkdir(parents=True)
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env,
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "WORKTREE_RENAME_FAILED")
        self.assertIn("stage=destination-exists", result["error"]["message"])
        branch = subprocess.run(
            ["git", "-C", str(old_path), "branch", "--show-current"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(branch, "ASK-7")

    def test_desktop_worktree_rename_is_refused_before_any_mutation(self) -> None:
        repo, old_path, new_path, _ = self.rename_fixture()
        git_log = Path(self.temp.name) / "git.log"
        hc_log = Path(self.temp.name) / "hc.log"
        self.log_git(git_log)
        self.stub_desktop( "exit 0")
        self.stub("hc", f'''printf '%s\\n' "$*" >> "{hc_log}"
test "$1 $2" = "server status"; exit $?''')
        completed, result = self.result(
            "worktree-rename", "--from", "ASK-7", "--to", "ASK-28",
            "--repo", str(repo), env=self.base_env,
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-desktop")
        self.assertEqual(result["op"], "worktree-rename")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")
        self.assertIn("git branch -m", result["error"]["message"])
        self.assertIn("git worktree move", result["error"]["message"])
        self.assertEqual(hc_log.read_text().splitlines(), ["server status"])
        self.assertFalse(git_log.exists(), "refusal must not invoke git")
        self.assertTrue(old_path.is_dir())
        self.assertFalse(new_path.exists())

    def test_tui_worktree_rename_requires_from_and_to_before_host_commands(self) -> None:
        log = Path(self.temp.name) / "calls.log"
        self.stub("herdr", f'printf "%s\\n" "$*" >> "{log}"')
        env = self.base_env | {"HERDR_ENV": "1"}
        for args, missing in (
            (("worktree-rename", "--from", "ASK-7"), "--to"),
            (("worktree-rename", "--to", "ASK-28"), "--from"),
            (("worktree-rename",), "--from"),
        ):
            with self.subTest(args=args):
                completed, result = self.result(*args, env=env)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(result["error"]["code"], "INVALID_ARGS")
                self.assertIn(missing, result["error"]["message"])
                self.assertFalse(log.exists(), "validation must not invoke herdr")

    # ------------------------------------------------------------------
    # workspace-get contract (ASK-30)
    # ------------------------------------------------------------------

    def stub_workspace_get(self, log: Path | None, body: str) -> None:
        """Herdr stub answering `workspace get <W>` from ``body``."""
        tail = f'printf \'%s\\n\' "$*" >> "{log}"\n' if log else ""
        self.stub("herdr", f'''{tail}if test "$1 $2" = "workspace get"; then
  {body}
fi
exit 1''')

    def test_tui_workspace_get_reports_found_from_nested_payload(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        payload = json.dumps({"result": {"workspace": {
            "workspace_id": "w1",
            "label": "ASK-30",
            "worktree": {"checkout_path": "/worktrees/repo/ASK-30"},
        }}})
        self.stub_workspace_get(log, f"printf '%s\\n' '{payload}'\n  exit 0")
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w1",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "workspace-get",
            "data": {
                "state": "found",
                "workspace_id": "w1",
                "label": "ASK-30",
                "checkout_path": "/worktrees/repo/ASK-30",
            },
        })
        self.assertEqual(log.read_text().splitlines(), ["workspace get w1"])

    def test_tui_workspace_get_reports_found_from_flat_payload(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        payload = json.dumps({
            "workspace_id": "w2",
            "label": "ASK-30",
            "checkout_path": "/worktrees/repo/ASK-30",
        })
        self.stub_workspace_get(log, f"printf '%s\\n' '{payload}'\n  exit 0")
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w2",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "workspace-get",
            "data": {
                "state": "found",
                "workspace_id": "w2",
                "label": "ASK-30",
                "checkout_path": "/worktrees/repo/ASK-30",
            },
        })
        self.assertEqual(log.read_text().splitlines(), ["workspace get w2"])

    def test_tui_workspace_get_reports_not_found_for_failing_absent_lookup(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub_workspace_get(
            log,
            "printf 'workspace w9 not found\\n' >&2\n  exit 7",
        )
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w9",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "workspace-get",
            "data": {"state": "not_found", "workspace_id": "w9"},
        })
        self.assertEqual(log.read_text().splitlines(), ["workspace get w9"])

    def test_tui_workspace_get_reports_not_found_for_exit_zero_absent_text(self) -> None:
        self.stub_workspace_get(
            None,
            "printf 'unknown workspace w9\\n'\n  exit 0",
        )
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w9",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "workspace-get",
            "data": {"state": "not_found", "workspace_id": "w9"},
        })

    def test_tui_workspace_get_failure_redacts_credentials(self) -> None:
        self.stub_workspace_get(
            None,
            "printf 'API_TOKEN=private-value\\nlookup denied\\n' >&2\n  exit 7",
        )
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w1",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "WORKSPACE_GET_FAILED")
        self.assertIn("lookup denied", result["error"]["message"])
        self.assertIn("[REDACTED SENSITIVE DIAGNOSTIC]", result["error"]["message"])
        self.assertNotIn("private-value", result["error"]["message"])

    def test_tui_workspace_get_unparseable_output_fails_typed(self) -> None:
        self.stub_workspace_get(None, "printf 'garbage payload\\n'\n  exit 0")
        completed, result = self.result(
            "workspace-get", "--workspace-id", "w1",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "WORKSPACE_GET_FAILED")
        self.assertIn("could not parse", result["error"]["message"])

    def test_tui_workspace_get_requires_workspace_id_before_host_command(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'printf "%s\\n" "$*" >> "{log}"')
        completed, result = self.result(
            "workspace-get",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("--workspace-id", result["error"]["message"])
        self.assertFalse(log.exists(), "validation must not invoke herdr")

    def test_tern_workspace_get_is_refused(self) -> None:
        completed, result = self.result("workspace-get", "--workspace-id", "w1")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_desktop_workspace_get_is_refused(self) -> None:
        self.stub_desktop( "exit 0")
        self.stub("hc", 'test "$1 $2" = "server status"; exit $?')
        completed, result = self.result("workspace-get", "--workspace-id", "w1")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-desktop")
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    # ------------------------------------------------------------------
    # workspace-rename contract (ASK-30)
    # ------------------------------------------------------------------

    def test_tui_workspace_rename_calls_host_and_escapes_label(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace rename"; then exit 0; fi
exit 1''')
        label = 'Renamed "ASK-30"'
        completed, result = self.result(
            "workspace-rename", "--workspace-id", "w1", "--label", label,
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result, {
            "ok": True,
            "runtime": "herdr-tui",
            "op": "workspace-rename",
            "data": {"renamed": 1, "workspace_id": "w1", "label": label},
        })
        self.assertEqual(log.read_text().splitlines(), [f"workspace rename w1 {label}"])
        self.assertIn('"label":"Renamed \\"ASK-30\\""', completed.stdout)

    def test_tui_workspace_rename_failure_redacts_credentials(self) -> None:
        self.stub("herdr", '''if test "$1 $2" = "workspace rename"; then
  printf 'Authorization: Bearer private-bearer\\nrename denied\\n' >&2
  exit 7
fi
exit 1''')
        completed, result = self.result(
            "workspace-rename", "--workspace-id", "w1", "--label", "ASK-30",
            env=self.base_env | {"HERDR_ENV": "1"},
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-tui")
        self.assertEqual(result["op"], "workspace-rename")
        self.assertEqual(result["error"]["code"], "WORKSPACE_RENAME_FAILED")
        self.assertIn("rename denied", result["error"]["message"])
        self.assertIn("[REDACTED SENSITIVE DIAGNOSTIC]", result["error"]["message"])
        self.assertNotIn("private-bearer", result["error"]["message"])

    def test_tui_workspace_rename_requires_workspace_id_and_label_before_host_command(self) -> None:
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'printf "%s\\n" "$*" >> "{log}"')
        env = self.base_env | {"HERDR_ENV": "1"}
        for args, missing in (
            (("workspace-rename", "--workspace-id", "w1"), "--label"),
            (("workspace-rename", "--label", "ASK-30"), "--workspace-id"),
        ):
            with self.subTest(args=args):
                completed, result = self.result(*args, env=env)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(result["op"], "workspace-rename")
                self.assertEqual(result["error"]["code"], "INVALID_ARGS")
                self.assertIn(missing, result["error"]["message"])
                self.assertFalse(log.exists(), "validation must not invoke herdr")

    def test_tern_workspace_rename_is_refused(self) -> None:
        completed, result = self.result(
            "workspace-rename", "--workspace-id", "w1", "--label", "ASK-30",
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_desktop_workspace_rename_is_refused(self) -> None:
        self.stub_desktop( "exit 0")
        self.stub("hc", 'test "$1 $2" = "server status"; exit $?')
        completed, result = self.result(
            "workspace-rename", "--workspace-id", "w1", "--label", "ASK-30",
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "herdr-desktop")
        self.assertEqual(result["op"], "workspace-rename")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    # ------------------------------------------------------------------
    # Vendored adapter parity (ASK-30)
    # ------------------------------------------------------------------

    def test_all_vendored_host_runtime_copies_are_byte_identical_and_define_rename_ops(self) -> None:
        copies = (
            ROOT / "skills" / "lib" / "host-runtime.sh",
            ROOT / "skills" / "kp-issue" / "lib" / "host-runtime.sh",
        )
        canonical = hashlib.sha256(copies[0].read_bytes()).hexdigest()
        for copy in copies:
            with self.subTest(copy=str(copy.relative_to(ROOT))):
                self.assertTrue(copy.is_file(), f"missing {copy}")
                self.assertEqual(
                    hashlib.sha256(copy.read_bytes()).hexdigest(),
                    canonical,
                    f"{copy.relative_to(ROOT)} differs from skills/lib/host-runtime.sh",
                )
                text = copy.read_text()
                for marker in (
                    "worktree-rename)",
                    "workspace-get)",
                    "workspace-rename)",
                    "hr_diagnostic() {",
                ):
                    self.assertIn(
                        marker,
                        text,
                        f"{copy.relative_to(ROOT)} must define {marker}",
                    )


if __name__ == "__main__":
    unittest.main()
