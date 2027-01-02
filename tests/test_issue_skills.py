"""Behavior tests for the kp-issue skills across host runtimes.

Covers the script-level behavior of kp-issue new / kp-issue plan /
kp-issue start / kp-issue finish under herdr-tui, herdr-desktop, and outside-host cases using
stubbed host binaries and a fixture git repo — never a live workspace, sidebar
order, or hard-coded IDs.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

class IssueSkillBehaviorTests(unittest.TestCase):
    def test_kp_issue_dispatcher_documents_agent_invocation_and_skill_loading(self) -> None:
        text = (SKILLS / "kp-issue" / "SKILL.md").read_text()
        for invocation in (
            "Codex: `$kp-issue <command> <inputs>`",
            "OpenCode: `@kp-issue <command> <inputs>`",
            "Pi/omp: `/skill:kp-issue <command> <inputs>`",
            "Common: `/kp-issue <command> <inputs>`",
        ):
            self.assertIn(invocation, text)
        self.assertIn("Load this skill through each agent's skill mechanism", text)
        self.assertIn("never executed as shell commands", text)
        self.assertIn("forwards the remaining tokens unchanged", text)

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.bin = Path(self.temp.name) / "bin"
        self.bin.mkdir()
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

    def fixture_repo(self) -> Path:
        repo = Path(self.temp.name) / "fixture-repo"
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

    def run_script(self, skill: str, *args: str, env: dict[str, str] | None = None, cwd: str | None = None) -> subprocess.CompletedProcess[str]:
        script = SKILLS / skill / "scripts" / "script.sh"
        return subprocess.run(
            ["bash", str(script), *args],
            text=True,
            capture_output=True,
            env=env or self.base_env,
            cwd=cwd,
            check=False,
        )

    def script_result(self, skill: str, *args: str, env: dict[str, str] | None = None, cwd: str | None = None) -> tuple[subprocess.CompletedProcess[str], dict]:
        completed = self.run_script(skill, *args, env=env, cwd=cwd)
        return completed, json.loads(completed.stdout)

    def runtime_result(self, skill: str, *args: str, env: dict[str, str] | None = None, cwd: str | None = None) -> tuple[subprocess.CompletedProcess[str], dict]:
        runtime = SKILLS / skill / "lib" / "host-runtime"
        completed = subprocess.run(
            ["bash", str(runtime), *args],
            text=True,
            capture_output=True,
            env=env or self.base_env,
            cwd=cwd,
            check=False,
        )
        return completed, json.loads(completed.stdout)

    # ------------------------------------------------------------------
    # kp-issue new: routing only — it must never touch host binaries
    # ------------------------------------------------------------------

    def test_kp_issue_new_delegates_to_kp_issue_start_and_never_hosts(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "new.md").read_text()
        self.assertIn("Invocation: `/kp-issue new <inputs>`", text)
        self.assertIn("kp-issue plan", text)
        self.assertIn("kp-issue start", text)
        self.assertIn("<skill-directory>/lib/host-runtime", text)
        self.assertIn("kanpal", text)
        for legacy in ("kp-issue-new", "kp-issue-plan", "kp-issue-start", "/skill:kp-issue-plan"):
            self.assertNotIn(legacy, text)
        for legacy_asset in ("skills/kp-issue-new/", "skills/kp-issue-plan/", "../kp-issue-"):
            self.assertNotIn(legacy_asset, text)
        for forbidden in ("herdr worktree", "herdr agent", "herdr workspace", "hc run", "hc send", "hc kill"):
            self.assertNotIn(forbidden, text)

    def test_kp_issue_new_post_creation_exit_gate_requires_structured_question(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "new.md").read_text()
        self.assertIn("Post-Creation Exit Gate", text)
        self.assertIn("ask_user_question", text)
        self.assertIn("NON-COMPLIANT", text)
        self.assertIn("Start planning", text)
        self.assertIn("kp-issue plan <issue-key>", text)
        self.assertIn("kp-issue start <issue-key>", text)
        self.assertNotIn("Start implementation", text)
        self.assertIn("Not now", text)
        self.assertIn("does NOT start a worktree", text)
        gate = text.split("Post-Creation Exit Gate", 1)[1]
        self.assertIn("one multiple-choice question", gate)
        self.assertIn("Other", gate)
        self.assertIn("Recommended:", gate)
        self.assertNotIn("allowOther` to `false", gate)
        self.assertIn("without an explicit structured answer", gate)
        self.assertIn("selecting `Start planning`", gate)

    def assert_question_gate(self, command: str, gate_name: str, gate: str) -> None:
        with self.subTest(command=command, gate=gate_name):
            self.assertIn("ask_user_question", gate)
            self.assertIn("one multiple-choice question", gate)
            self.assertRegex(gate, r"(?i)(?:recommended option first|(?:put|place).{0,100}\bfirst\b)")
            self.assertRegex(gate, r"(?i)description (?:must )?begin(?:ning)? (?:with )?`Recommended:`")
            self.assertIn("explain", gate.lower())
            self.assertIn("Other", gate)

    def test_kp_issue_confirmation_gates_use_portable_question_contract(self) -> None:
        def gate(text: str, start: str, end: str) -> str:
            self.assertIn(start, text)
            begin = text.index(start)
            finish = text.find(end, begin + len(start)) if end else -1
            return text[begin:finish if finish >= 0 else None]

        new = (SKILLS / "kp-issue" / "commands" / "new.md").read_text()
        self.assert_question_gate("new", "draft approval", gate(new, "5. Build the complete issue draft", "7. NEVER create"))
        self.assert_question_gate("new", "post-create decision", gate(new, "10. **Post-Creation Exit Gate", "12. If issue creation"))

        plan = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        workflow = self.md_section(plan, "Workflow")
        self.assert_question_gate("plan", "discovery direction", gate(workflow, "### 5. Run discovery", "### 6. Generate"))
        self.assert_question_gate("plan", "unknown planning context", gate(plan, "`unknown` — the caller", "1. For `herdr-tui`"))
        spec = gate(workflow, "### 6. Generate and get approval", "### 7. Verify files")
        for phase in ("Requirements", "Design", "Tasks"):
            self.assert_question_gate("plan", f"{phase.lower()} approval", gate(spec, f"**{phase}:**", f"**{ {'Requirements':'Design','Design':'Tasks','Tasks':'For Path D or E'}[phase]}"))
        self.assert_question_gate("plan", "final start decision", gate(workflow, "6. For spec-backed paths only, after `todo` is verified", "If the question is cancelled"))

        finish = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assert_question_gate("finish", "interactive plan", gate(finish, "**`AUTO_YES=false`**: Ask with", "   2. Resolve `<main-checkout>`"))
        knowledge = gate(finish, "## Knowledge review gate", "## Lessons learned")
        self.assert_question_gate("finish", "knowledge review", gate(knowledge, "2. **`AUTO_YES=false`**", "3. `Revise knowledge`"))
        self.assert_question_gate("finish", "closure confirmation", gate(knowledge, "5. `Approve knowledge`", "6. Log both approvals"))
        self.assert_question_gate("finish", "unsafe-state decisions", gate(finish, "Every interactive confirmation gate", "1. MUST use"))
        self.assertIn("AUTO_YES=true", finish)
        self.assertIn("without calling `ask_user_question`", finish)
        self.assertIn("record `Approved before closing issue`", finish)
        self.assertIn("record `Approve knowledge` as pre-approved", finish)

        rename = (SKILLS / "kp-issue" / "commands" / "rename.md").read_text()
        location = gate(rename, "## Spec folder location", "## Host and git rename")
        self.assert_question_gate("rename", "zero matches", gate(location, "- Zero matches:", "- Multiple matches:"))
        self.assert_question_gate("rename", "multiple matches", gate(location, "- Multiple matches:", "- A folder that belongs"))

    # ------------------------------------------------------------------
    # kp-issue start across runtimes
    # ------------------------------------------------------------------

    def test_kp_issue_start_document_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        self.assertIn("# kp-issue start", text)
        self.assertIn("Invocation: `/kp-issue start <issue-key> [--no-spec]`", text)
        self.assertIn("exactly one issue key", text)
        self.assertIn("<skill-directory>/lib/host-runtime", text)
        self.assertIn("'/skill:kp-issue start <issue-key>'", text)
        self.assertIn("kp-issue finish", text)
        self.assertIn("kp-issue plan", text)
        self.assertIn("Worktree gate", text)
        self.assertIn("Skill selection policy", text)
        self.assertIn("Specification handoff", text)
        self.assertIn("in-review", text)
        for legacy in ("kp-issue-start", "kp-issue-finish", "kp-issue-plan", "/skill:kp-issue-start"):
            self.assertNotIn(legacy, text)
        for legacy_asset in ("skills/kp-issue-start/", "skills/kp-issue-finish/", "../kp-issue-"):
            self.assertNotIn(legacy_asset, text)
        for forbidden in ("herdr worktree", "herdr agent", "hc run", "hc send", "hc kill"):
            self.assertNotIn(forbidden, text)

    def test_kp_issue_start_mode_argument_and_default_spec_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        self.assertIn("Invocation: `/kp-issue start <issue-key> [--no-spec]`", text)
        self.assertIn("either order", text)
        self.assertIn("exactly one issue key", text)
        self.assertIn("Without `--no-spec`", text)
        self.assertIn("approvals.requirements.approved", text)
        self.assertIn("approvals.design.approved", text)
        self.assertIn("approvals.tasks.approved", text)
        self.assertIn("Do not invoke `/kiro-impl` until all three approval flags are `true`", text)
        self.assertIn("A missing, ambiguous, or unapproved specification", text)
        self.assertIn("If no issue key is supplied", text)
        self.assertIn("Worktree gate", text)
        self.assertIn("runtime", text)

    def test_kp_issue_start_validates_identity_before_any_issue_mutation_or_host_launch(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        workflow = text.split("## Instructions", 1)[1]
        issue_lookup = workflow.index("kanpal_get_issue")
        worktree_lookup = workflow.index("worktree-lookup --issue")
        identity_lookup = workflow.index("kanpal_get_me")
        assignment = workflow.index("kanpal_assign_issue")
        status_transition = workflow.index("kanpal_update_issue")
        host_detection = workflow.index("host-runtime detect")

        self.assertLess(issue_lookup, worktree_lookup)
        self.assertLess(worktree_lookup, identity_lookup)
        self.assertLess(identity_lookup, assignment)
        self.assertLess(identity_lookup, status_transition)
        self.assertLess(identity_lookup, host_detection)
        identity_step = workflow.split("4. Always read the authenticated coding-agent identity", 1)[1].split("\n5. ", 1)[0]
        self.assertIn("even when the issue already has an assignee", identity_step)
        self.assertIn("Use its `id` as the self-assignment ID", identity_step)
        self.assertIn("stop before assigning or changing issue status", identity_step)
        self.assertIn("identity is missing or malformed", identity_step)
        self.assertIn("registry call fails", identity_step)
        self.assertIn("built-in runtime is unregistered", identity_step)
        self.assertIn("Never infer OMP from the host UI", identity_step)
        self.assertIn("installed `omp` executable", identity_step)

    def test_kp_issue_start_routes_omp_by_authenticated_runtime_and_preserves_other_routes(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        self.assertIn('runtime.type == "custom"', text)
        self.assertIn('runtime.name == "OMP"', text)
        self.assertIn("its command is configured", text)
        self.assertIn("kanpal_list_agent_runtimes", text)
        self.assertIn("omp --auto-approve --goal", text)
        self.assertIn("skip the managed-host Pi bootstrap", text)
        self.assertIn("do not invoke `/goal`", text)
        self.assertIn("Do not invoke Pi `/goal`, `/kiro-impl`, or managed-host Pi bootstrap on this path", text)
        self.assertIn("exact `runtime_type` match in the returned registry", text)
        self.assertIn("complete non-OMP custom runtime", text)
        self.assertIn("managed host that supports agent launch", text)
        self.assertIn("identity cannot be verified", text)

    def test_kp_issue_start_omp_goal_contains_mode_scope_and_worktree_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        omp_goal = text.split("For OMP, construct the goal and launch as follows:", 1)[1].split("After any successful handoff", 1)[0]

        self.assertIn("approved specification directory", omp_goal)
        self.assertIn("ordered tasks", omp_goal)
        self.assertIn("issue description, and acceptance criteria", omp_goal)
        self.assertIn("issue key", omp_goal)
        self.assertIn("existing linked issue worktree", omp_goal)
        self.assertIn("TDD", omp_goal)
        self.assertIn("task-specific validation", omp_goal)
        self.assertIn("actual command/result evidence", omp_goal)
        self.assertIn("honest reporting of failed or unrun checks", omp_goal)
        self.assertIn("omp --auto-approve --goal", omp_goal)

    def test_kp_issue_start_omp_goal_stops_on_missing_scope_and_reports_launch_failures(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        omp_goal = text.split("For OMP, construct the goal and launch as follows:", 1)[1].split("After any successful handoff", 1)[0]
        status_step = text.split("6. If the issue status", 1)[1].split("\n7. ", 1)[0]

        self.assertIn("Require the issue key, verified worktree path, and selected mode before launch", omp_goal)
        self.assertIn("stop and report what is missing", omp_goal)
        self.assertIn("If the executable is unavailable or the launch fails, report the failure", omp_goal)
        self.assertIn("do not claim implementation started", omp_goal)
        self.assertIn("Leave the issue `in-progress`; do not attempt a status rollback", omp_goal)
        self.assertIn("change the status to `in-progress`", status_step)

    def test_kp_issue_start_direct_handoff_and_evidence_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        self.assertIn("without requiring a Kiro specification", text)
        self.assertIn("compatible `/goal` provider", text)
        self.assertIn("if it is unavailable, stop", text)
        self.assertIn("invoke `/goal`", text)
        self.assertIn("test-driven development", text)
        self.assertIn("verification-before-completion", text)
        self.assertIn("measurable evidence", text)
        self.assertIn("reviewable evidence", text)
        self.assertIn("tmonk/pi-goal-x", text)
        self.assertIn("Pi and oh-my-pi", text)
        self.assertIn("does not automatically load", text)
        self.assertIn("verification result", text)
        self.assertIn("do not describe the work as successfully verified", text)

    def test_kp_issue_start_routes_pi_inline_under_tern_host(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        runtime_step = text.split("7. If the Worktree gate", 1)[1].split("\n8. Run the Worktree gate", 1)[0]

        self.assertIn("verified `pi` runtime under Tern", runtime_step)
        self.assertIn("continue in the current Pi session", runtime_step)
        self.assertIn("existing worktree gate", runtime_step)
        self.assertIn("Do not invoke `agent-start`", runtime_step)
        self.assertIn("spec-backed `/kiro-impl` handoff", runtime_step)
        self.assertIn("direct `/goal` handoff", runtime_step)

    def test_kp_issue_start_routes_registered_builtins_and_other_custom_runtimes(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        non_omp_step = text.split("For a verified non-OMP runtime", 1)[1].split("Run the Worktree gate", 1)[0]
        self.assertIn("host-runtime detect", non_omp_step)
        self.assertIn("herdr-tui", non_omp_step)
        self.assertIn("herdr-desktop", non_omp_step)
        self.assertIn("load `kiro-impl`", text)
        self.assertIn("invoke `/kiro-impl`", text)
        self.assertIn("require an available `/goal` command", text)
        self.assertIn("Other coding agents need a compatible extension or plugin", text)
    def test_kp_issue_start_managed_launch_preserves_no_spec(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        launch_commands = [line for line in text.splitlines() if "agent-start --issue" in line]
        self.assertGreaterEqual(len(launch_commands), 4)
        direct_prompt = "'/skill:kp-issue start <issue-key> --no-spec'"
        default_prompt = "'/skill:kp-issue start <issue-key>'"
        self.assertGreaterEqual(sum(direct_prompt in line for line in launch_commands), 2)
        self.assertGreaterEqual(sum(default_prompt in line for line in launch_commands), 2)

    def test_kp_issue_start_dependency_and_workflow_guidance(self) -> None:
        dependencies = (ROOT / "docs" / "skill-dependencies.md").read_text()
        workflow = (ROOT / "docs" / "skills" / "kp-issue" / "workflow.md").read_text()
        for dependency in (
            "test-driven-development",
            "verification-before-completion",
            "where available",
            "tmonk/pi-goal-x",
            "Pi and oh-my-pi",
            "extension or plugin",
        ):
            self.assertIn(dependency, dependencies)
        self.assertIn("/goal", workflow)
        self.assertIn("--no-spec", workflow)
        self.assertIn("in-review", workflow)

    def test_kp_issue_start_detects_tern_and_creates_worktree(self) -> None:
        repo = self.fixture_repo()
        _, detected = self.script_result("kp-issue", "detect", cwd=str(repo))
        self.assertTrue(detected["ok"])
        self.assertEqual(detected["runtime"], "tern")
        _, created = self.script_result(
            "kp-issue", "worktree-create", "--issue", "ASK-5",
            "--base", "main", "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(created["ok"])
        expected = self.worktree_root / repo.name / "ASK-5"
        self.assertEqual(Path(created["data"]["worktree_path"]).resolve(), expected.resolve())
        self.assertTrue(expected.is_dir())

    def test_kp_issue_start_refuses_agent_ops_in_tern(self) -> None:
        repo = self.fixture_repo()
        completed, result = self.script_result(
            "kp-issue", "agent-start", "--issue", "ASK-5",
            "--args", "pi", cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_kp_issue_start_tui_creates_worktree_without_focus(self) -> None:
        repo = self.fixture_repo()
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"wpar","worktree":{{"checkout_path":"{repo}","repo_root":"{repo}","is_linked_worktree":false}}}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "worktree create" || test "$1 $2" = "worktree open" || test "$1 $2" = "agent start" || test "$1 $2" = "agent prompt" || test "$1 $2" = "workspace close"; then printf '{{"result":{{"workspace":{{"workspace_id":"w1"}}}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane list"; then printf '{{"result":{{"panes":[{{"pane_id":"w1:p1"}}]}}}}\\n'; exit 0; fi
exit 1''')
        env = self.base_env | {"HERDR_ENV": "1"}
        _, created = self.script_result(
            "kp-issue", "worktree-create", "--issue", "KP-7",
            "--base", "main", "--repo", str(repo), env=env,
        )
        self.assertTrue(created["ok"])
        self.assertIn("--no-focus", log.read_text())
        _, started = self.script_result(
            "kp-issue", "agent-start", "--issue", "KP-7",
            "--workspace", "w1", "--args", "pi", env=env,
        )
        self.assertTrue(started["ok"])
        self.assertEqual(started["data"]["pane_id"], "w1:p1")
        completed, _ = self.script_result(
            "kp-issue", "agent-start", "--issue", "KP-7",
            "--args", "pi", env=env,
        )
        self.assertNotEqual(completed.returncode, 0)

    def test_documented_tui_launch_uses_created_workspace(self) -> None:
        repo = self.fixture_repo()
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"wpar","worktree":{{"checkout_path":"{repo}","repo_root":"{repo}","is_linked_worktree":false}}}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "worktree create"; then printf '{{"result":{{"workspace":{{"workspace_id":"created42"}}}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent list"; then printf '{{"result":{{"agents":[]}}}}\\n'; exit 0; fi
if test "$1 $2" = "pane list" && test "$3 $4" = "--workspace created42"; then printf '{{"result":{{"panes":[{{"pane_id":"created42:p1"}}]}}}}\\n'; exit 0; fi
if test "$1 $2" = "agent start"; then exit 0; fi
exit 1''')
        env = self.base_env | {"HERDR_ENV": "1"}
        _, created = self.runtime_result(
            "kp-issue", "worktree-create", "--issue", "KP-7",
            "--base", "main", "--repo", str(repo), env=env, cwd=str(repo),
        )
        self.assertTrue(created["ok"])
        workspace = created["data"]["workspace_id"]
        text = (SKILLS / "kp-issue" / "commands" / "start.md").read_text()
        command = next(line.strip() for line in text.splitlines() if line.strip().startswith("bash <skill-directory>/lib/host-runtime agent-start"))
        command = command.replace("<skill-directory>", shlex.quote(str(SKILLS / "kp-issue")))
        command = command.replace("<issue-key>", "KP-7").replace("<workspace-id>", workspace)
        completed = subprocess.run(shlex.split(command), env=env, cwd=str(repo), text=True, capture_output=True)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        started = json.loads(completed.stdout)
        self.assertEqual(started["data"]["workspace_id"], "created42")
        self.assertEqual(started["data"]["pane_id"], "created42:p1")
        self.assertIn("pane list --workspace created42", log.read_text())

    def test_kp_issue_start_unknown_runtime_is_a_stop_condition(self) -> None:
        self.stub("herdr-app", "exit 0")
        self.stub("hc", "exit 7")
        repo = self.fixture_repo()
        env = self.base_env | {
            "TERM_PROGRAM": "ghostty",
            "HC_TERMINAL_ID": "terminal-1",
            "HC_TERMINAL_SOCKET": "/tmp/terminal.sock",
        }
        completed, result = self.script_result(
            "kp-issue", "worktree-create", "--issue", "KP-7",
            "--base", "main", "--repo", str(repo), env=env, cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_kp_issue_start_worktree_lookup_missing_issue_fails(self) -> None:
        repo = self.fixture_repo()
        completed, result = self.script_result(
            "kp-issue", "worktree-lookup", "--issue", "NOPE-1",
            "--repo", str(repo), cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["error"]["code"], "WORKTREE_NOT_FOUND")

    # ------------------------------------------------------------------
    # kp-issue plan: entry routing, recursion prevention, launch safety
    # ------------------------------------------------------------------

    def test_kp_issue_plan_routes_entry_through_planning_context_before_launch(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        self.assertIn("# kp-issue plan", text)
        self.assertIn("Invocation: `/kp-issue plan <issue-key>`", text)
        self.assertIn("planning-context", text)
        self.assertIn("before any launch", text.lower())
        # current → continue in this session without launching another planner
        self.assertIn("`current`", text)
        self.assertIn("Do NOT launch another planner", text)
        # unknown → explicit operator confirmation
        self.assertIn("`unknown`", text)
        self.assertIn("ask_user_question", text)
        self.assertIn("stops without launching", text)
        self.assertIn("<skill-directory>/lib/host-runtime", text)
        self.assertIn("<skill-directory>/scripts/zx-import.sh", text)
        self.assertIn("/kp-issue start <issue-key>", text)
        for legacy in ("kp-issue-plan", "kp-issue-start", "/skill:kp-issue-plan"):
            self.assertNotIn(legacy, text)
        for legacy_asset in ("skills/kp-issue-new/", "skills/kp-issue-plan/", "../kp-issue-"):
            self.assertNotIn(legacy_asset, text)

    def test_kp_issue_plan_calls_standalone_codegraph_sync_script(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        worktree_setup = text.split("### 2. Create or locate the isolated worktree", 1)[1].split("### 3. Open the workspace", 1)[0]
        self.assertIn("scripts/codegraph-sync.sh", worktree_setup)
        self.assertNotIn("function codegraph-sync", worktree_setup)
        self.assertLess(worktree_setup.index("worktree-create"), worktree_setup.index("codegraph-sync.sh"))

        script = SKILLS / "kp-issue" / "scripts" / "codegraph-sync.sh"
        codegraph_log = Path(self.temp.name) / "codegraph.log"
        self.stub("codegraph", '''printf '%s\\n' "$1" >> "$CODEGRAPH_LOG"
if test "${CODEGRAPH_FAIL:-}" = "$1"; then exit "${CODEGRAPH_FAIL_STATUS:-23}"; fi
if test "$1" = status; then printf '%s\\n' "$CODEGRAPH_STATUS"; fi''')

        cases = (
            ("fresh", '{"initialized":false}', "", 0, ["status", "init"]),
            ("initialized", '{"initialized":true}', "", 0, ["status", "index"]),
            ("status_failure", '{"initialized":false}', "status", 23, ["status"]),
            ("init_failure", '{"initialized":false}', "init", 23, ["status", "init"]),
            ("index_failure", '{"initialized":true}', "index", 24, ["status", "index"]),
            ("invalid_status", '{"initialized":"false"}', "", None, ["status"]),
        )
        for name, status, failed_command, expected_exit, expected_calls in cases:
            with self.subTest(case=name):
                worktree = Path(self.temp.name) / name
                worktree.mkdir()
                codegraph_log.unlink(missing_ok=True)
                env = self.base_env | {
                    "CODEGRAPH_LOG": str(codegraph_log),
                    "CODEGRAPH_FAIL": failed_command,
                    "CODEGRAPH_FAIL_STATUS": "23" if failed_command != "index" else "24",
                    "CODEGRAPH_STATUS": status,
                }
                completed = subprocess.run(
                    ["sh", str(script), str(worktree)],
                    text=True,
                    capture_output=True,
                    env=env,
                    check=False,
                )
                calls = codegraph_log.read_text().splitlines() if codegraph_log.exists() else []
                if expected_exit is None:
                    self.assertNotEqual(completed.returncode, 0, completed.stdout + completed.stderr)
                else:
                    self.assertEqual(completed.returncode, expected_exit, completed.stdout + completed.stderr)
                self.assertEqual(calls, expected_calls)

    def test_kp_issue_plan_scopes_start_gate_to_spec_backed_paths(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        rules = text.split("## Rules", 1)[1].split("## Workflow", 1)[0]
        self.assertIn("For spec-backed paths, do not start implementation or invoke `kp-issue start <issue-key>`", rules)
        self.assertIn("For Path B, ask about `/kp-issue start <issue-key> --no-spec` only after the no-spec handoff is reported and final `todo` status is verified;", text)
        self.assertIn("invoke it only after an explicit recognized Yes answer.", text)

    def test_kp_issue_plan_has_explicit_no_spec_handoff(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        self.assertIn("### No-spec-needed handoff", text)
        handoff = text.split("### No-spec-needed handoff", 1)[1].split("### 6.", 1)[0]
        self.assertIn("Path B", handoff)
        self.assertIn("Before advertising `/kp-issue start <issue-key> --no-spec`, verify that the implementation baseline supports that command", handoff)
        self.assertIn("direct implementation handoff", handoff)
        self.assertIn("state that no specification was created", handoff)
        self.assertIn("include the discovery rationale", handoff)
        self.assertIn("require `brief.md`, `spec.json`, `requirements.md`, `design.md`, `tasks.md`", handoff)
        self.assertIn("Preserve the existing assignee", handoff)
        self.assertIn("self-assign before the status transition", handoff)
        self.assertIn("todo", handoff)
        self.assertIn("missing, fails, or does not explicitly state", handoff)
        self.assertIn("stop without advancing issue status and report the actual issue status", handoff)
        self.assertIn("If status verification fails, state that the issue was not verified as `todo` and show its actual status.", text)
        self.assertLess(text.index("include the no-spec discovery rationale and label the result as a direct implementation handoff"), text.index("Do you want to run `/kp-issue start <issue-key> --no-spec`?"))
        self.assertLess(text.index("verify the final status is `todo`"), text.index("Do you want to run `/kp-issue start <issue-key> --no-spec`?"))
        no_spec_question = text.split("5. For Path B,", 1)[1].split("6. For spec-backed paths only", 1)[0]
        self.assertIn("Do not ask this question if the transition or final status verification fails.", no_spec_question)
        self.assertIn("ask_user_question", no_spec_question)
        self.assertIn("one multiple-choice question", no_spec_question)
        self.assertLess(no_spec_question.index("**Yes**"), no_spec_question.index("**No**"))
        self.assertIn("Put **Yes** first with a description beginning `Recommended:`", no_spec_question)
        self.assertIn("No", no_spec_question)
        self.assertIn("Other", no_spec_question)
        self.assertIn("Only an explicit recognized **Yes** answer invokes `/kp-issue start <issue-key> --no-spec`.", no_spec_question)
        self.assertIn("No, Other, cancellation, no answer, tool failure, or an unrecognized answer does not start implementation and leaves it available for later.", no_spec_question)
        self.assertIn("For Path A, follow `kiro-discovery`'s recommendation and update the existing spec through the applicable approval path", text)
        self.assertIn("do not create a duplicate spec", text)
        self.assertIn("For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md`", text)
        self.assertIn("written by discovery as the source for the next phase", text)
        self.assertIn("For Path D or E, complete this sequence for every new spec required for the issue, in dependency order", text)
        requirements_approval = text.index("Only an explicit **Approve requirements** answer")
        design_approval = text.index("Only an explicit **Approve design** answer")
        tasks_approval = text.index("Only an explicit **Approve tasks** answer")
        todo_transition = text.index('Call `kanpal_update_issue` with `{"id":"<issue-id>","status":"todo"}`')
        spec_start_prompt = text.index("Do you want to proceed with `/kp-issue start <issue-key>`?")
        self.assertLess(requirements_approval, design_approval)
        self.assertLess(design_approval, tasks_approval)
        self.assertLess(tasks_approval, todo_transition)
        self.assertLess(todo_transition, spec_start_prompt)
        self.assertIn("For spec-backed paths, verify every spec required by the approved discovery", text)
        self.assertIn("approvals.requirements.generated: true` and `approved: true", text)
        self.assertIn("approvals.design.generated: true` and `approved: true", text)
        self.assertIn("approvals.tasks.generated: true` and `approved: true", text)
        self.assertIn("Only an explicit recognized **Yes** answer invokes `kp-issue start <issue-key>`", text)
        self.assertIn("If the question is cancelled, unanswered, or the tool is unavailable, do not invoke `kp-issue start`", text)
        self.assertIn("If any applicable check fails, keep the issue in `backlog`", text)
        self.assertIn("Do not ask this question if the transition or final status verification fails.", text)
        self.assertIn("If status verification fails, state that the issue was not verified as `todo` and show its actual status.", text)
        rules = self.md_section(text, "Rules")
        self.assertIn("For spec-backed paths, do not move the issue to `todo` until the user has approved the discovery direction and the requirements, design, and tasks", rules)

    def test_kp_issue_plan_fails_closed_on_discovery_and_status_failures(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        discovery = text.split("### 5. Run discovery and obtain direction approval", 1)[1].split("### No-spec-needed handoff", 1)[0]
        no_spec = text.split("### No-spec-needed handoff", 1)[1].split("### 6. Generate and get approval for the specification", 1)[0]
        verification = text.split("### 7. Verify files and approvals", 1)[1].split("### 8. Move the issue to todo and report", 1)[0]
        status_report = text.split("### 8. Move the issue to todo and report", 1)[1]
        path_b_question = status_report.split("5. For Path B,", 1)[1].split("6. For spec-backed paths only", 1)[0]
        spec_question = status_report.split("6. For spec-backed paths only", 1)[1]

        failure_statement = "If discovery is missing, fails, or does not explicitly state that no spec is needed"
        self.assertIn(failure_statement, no_spec)
        failure_clause = no_spec.split(failure_statement, 1)[1].split("After the Path B issue", 1)[0]
        self.assertIn("stop without advancing issue status", failure_clause)
        self.assertIn("report the actual issue status", failure_clause)
        self.assertIn("missing, failed, or ambiguous", no_spec)
        self.assertIn("Do not treat a missing or unclear discovery result as Path B.", discovery)
        todo_transition = text.index('Call `kanpal_update_issue` with `{"id":"<issue-id>","status":"todo"}`')
        failure_index = text.index(failure_statement)
        self.assertLess(failure_index, todo_transition)
        for start_question in (
            "Do you want to run `/kp-issue start <issue-key> --no-spec`?",
            "Do you want to proceed with `/kp-issue start <issue-key>`?",
        ):
            with self.subTest(discovery_failure_blocks=start_question):
                self.assertLess(failure_index, text.index(start_question))

        self.assertIn("Only an explicit recognized **Yes** answer invokes `/kp-issue start <issue-key> --no-spec`", path_b_question)
        self.assertIn("Do not ask this question if the transition or final status verification fails.", path_b_question)
        self.assertIn("No, Other, cancellation, no answer, tool failure, or an unrecognized answer does not start implementation", path_b_question)
        self.assertIn("If any applicable check fails, keep the issue in `backlog`, report the exact blocker, and stop.", verification)
        self.assertIn("If status verification fails, state that the issue was not verified as `todo` and show its actual status.", status_report)
        self.assertIn("Do not ask this question if the transition or final status verification fails.", status_report)
        self.assertLess(text.index("Call `kanpal_get_issue` again to verify the final status is `todo`."), text.index("Do you want to run `/kp-issue start <issue-key> --no-spec`?"))
        final_todo_verification = text.index("Call `kanpal_get_issue` again to verify the final status is `todo`.")
        path_b_start_question = text.index("Do you want to run `/kp-issue start <issue-key> --no-spec`?")
        spec_start_question = "Do you want to proceed with `/kp-issue start <issue-key>`?"
        self.assertLess(final_todo_verification, path_b_start_question)
        self.assertLess(final_todo_verification, text.index(spec_start_question))
        self.assertIn(", after `todo` is verified", spec_question)
        self.assertIn("Only an explicit recognized **Yes** answer invokes `kp-issue start <issue-key>`", spec_question)
        self.assertLess(status_report.index("If status verification fails"), status_report.index(spec_start_question))

    def test_kp_issue_plan_paths_a_cde_use_discovery_brief_and_approval_sequence(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        discovery = text.split("### 5. Run discovery and obtain direction approval", 1)[1].split("### No-spec-needed handoff", 1)[0]
        generation = text.split("### 6. Generate and get approval for the specification", 1)[1].split("### 7. Verify files and approvals", 1)[0]

        self.assertIn("For Path A, follow `kiro-discovery`'s recommendation and update the existing spec through the applicable approval path", discovery)
        self.assertIn("do not create a duplicate spec", discovery)
        self.assertIn("For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md`", discovery)
        self.assertIn("written by discovery as the source for the next phase", discovery)
        self.assertIn("For Path C, D, or E, present the path and proposed direction/decomposition", discovery)
        cde_path_clause = next(line for line in discovery.splitlines() if "For Paths C, D, and E, use" in line)
        shared_spec_flow = "For each spec-backed path, follow the matching Kiro skills in order"
        multi_spec_flow = "For Path D or E, complete this sequence for every new spec required for the issue, in dependency order"
        path_contracts = {
            "A": (
                (discovery, "For Path A, follow `kiro-discovery`'s recommendation and update the existing spec through the applicable approval path"),
                (discovery, "do not create a duplicate spec"),
                (generation, shared_spec_flow),
            ),
            "C": (
                (discovery, "For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md`"),
                (discovery, "written by discovery as the source for the next phase"),
                (discovery, "For Path C, D, or E, present the path and proposed direction/decomposition"),
                (generation, shared_spec_flow),
            ),
            "D": (
                (discovery, "For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md`"),
                (discovery, "written by discovery as the source for the next phase"),
                (generation, multi_spec_flow),
                (generation, shared_spec_flow),
            ),
            "E": (
                (discovery, "For Paths C, D, and E, use `.kiro/specs/<feature>/brief.md`"),
                (discovery, "written by discovery as the source for the next phase"),
                (generation, multi_spec_flow),
                (generation, shared_spec_flow),
            ),
        }
        for path, clauses in path_contracts.items():
            with self.subTest(path=path):
                if path in ("C", "D", "E"):
                    self.assertIn(path, cde_path_clause)
                for section, clause in clauses:
                    self.assertIn(clause, section)
                for phase, skill in (("Requirements", "kiro-spec-requirements"), ("Design", "kiro-spec-design"), ("Tasks", "kiro-spec-tasks")):
                    phase_clause = generation.split(f"**{phase}:**", 1)[1].split("\n", 1)[0]
                    self.assertIn(skill, phase_clause)
                    self.assertIn(f"Only an explicit **Approve {phase.lower()}** answer", phase_clause)
        approval_start = text.index("Only an explicit **Approve requirements** answer")
        approval_design = text.index("Only an explicit **Approve design** answer")
        approval_tasks = text.index("Only an explicit **Approve tasks** answer")
        todo_transition = text.index('Call `kanpal_update_issue` with `{"id":"<issue-id>","status":"todo"}`')
        self.assertLess(approval_start, approval_design)
        self.assertLess(approval_design, approval_tasks)
        self.assertLess(approval_tasks, todo_transition)

        self.assertIn("For spec-backed paths, verify every spec required by the approved discovery", text)
        for approval in ("requirements", "design", "tasks"):
            self.assertIn(f"approvals.{approval}.generated: true` and `approved: true", text)

        path_b_start = text.index("Do you want to run `/kp-issue start <issue-key> --no-spec`?")
        spec_start = text.index("Do you want to proceed with `/kp-issue start <issue-key>`?")
        self.assertLess(todo_transition, path_b_start)
        self.assertLess(todo_transition, spec_start)
        self.assertIn("If any applicable check fails, keep the issue in `backlog`", text)
        self.assertIn("Do not ask this question if the transition or final status verification fails.", text)
        self.assertIn("If status verification fails", text)
        self.assertIn("Only an explicit recognized **Yes** answer invokes `kp-issue start <issue-key>`", text)

    def test_kp_issue_workflow_overview_matches_path_b_and_spec_backed_routes(self) -> None:
        overview = (ROOT / "docs" / "skills" / "kp-issue" / "workflow.md").read_text()
        plan = overview.split("subgraph Plan[", 1)[1].split("    end", 1)[0]

        self.assertIn("P7B --> P7C{Start no-spec implementation?}", plan)
        self.assertIn("P7C -- Yes: explicit answer --> P7D[Invoke /kp-issue start <issue-key> --no-spec]", plan)
        self.assertIn("P7C -- No, Other, cancel, no answer, tool failure, or unrecognized --> P7E[Leave implementation for later]", plan)
        self.assertLess(plan.index("P7B[Verify rationale; preserve or self-assign; set todo; verify]"), plan.index("P7C{Start no-spec implementation?}"))
        self.assertIn("P9[Assign if needed; set todo; verify todo]", plan)
        self.assertIn("P9 --> P10{Explicitly select Yes to start?}", plan)
        self.assertIn("P10 -- Yes --> S", plan)
        self.assertIn("P10 -- No or no approval --> PY[Leave verified spec in todo]", plan)
        for spec_phase, review_gates in (("requirements", "review gate"), ("design", "review gate"), ("tasks", "both review gates")):
            with self.subTest(spec_phase=spec_phase):
                self.assertIn(f"Generate {spec_phase}; pass {review_gates}; request explicit approval", plan)
                self.assertIn(f"Record {spec_phase} approval", plan)
        self.assertLess(plan.index("P7L[Generate requirements"), plan.index("P7O[Generate design"))
        self.assertLess(plan.index("P7O[Generate design"), plan.index("P7R[Generate tasks"))
        self.assertLess(plan.index("P7R[Generate tasks"), plan.index("P9[Assign if needed; set todo; verify todo]"))

    def test_kp_issue_plan_launches_with_reuse_disabled(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        for command_line in (line for line in text.splitlines() if "host-runtime agent-start" in line):
            self.assertIn("--no-reuse", command_line)
        self.assertIn("--no-reuse", text)
        self.assertIn("never reuses an idle agent", text)
        self.assertIn("'/skill:kp-issue plan <issue-key>'", text)

    def test_kp_issue_plan_preserves_revalidation_and_failure_safety(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "plan.md").read_text()
        self.assertIn("revalidate", text.lower())
        self.assertIn("backlog", text)
        self.assertIn("invoking this skill again", text)
        self.assertIn("issue status must never have advanced", text)
        self.assertIn("leave the issue status unchanged", text)

    def test_kp_issue_plan_vendored_adapter_exposes_planning_context(self) -> None:
        repo = self.fixture_repo()
        self.stub("herdr", 'printf "{}\\n"')
        env = self.base_env | {"HERDR_ENV": "1"}
        completed, _ = self.runtime_result(
            "kp-issue", "planning-context", "--issue", "NOPE-1",
            "--repo", str(repo), "--workspace", "w1",
            env=env, cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout.count("\n"), 1)
        self.assertEqual(json.loads(completed.stdout)["error"]["code"], "WORKTREE_NOT_FOUND")

    def test_kp_issue_plan_tern_context_is_current_in_issue_worktree(self) -> None:
        repo = self.fixture_repo()
        _, created = self.runtime_result(
            "kp-issue", "worktree-create", "--issue", "KP-41",
            "--base", "main", "--repo", str(repo), env=self.base_env, cwd=str(repo),
        )
        self.assertTrue(created["ok"], created)
        wt_path = Path(created["data"]["worktree_path"]).resolve()
        _, context = self.runtime_result(
            "kp-issue", "planning-context", "--issue", "KP-41", "--repo", str(repo),
            env=self.base_env, cwd=str(wt_path),
        )
        self.assertTrue(context["ok"], context)
        self.assertEqual(context["runtime"], "tern")
        self.assertEqual(context["data"]["context"], "current")
        self.assertEqual(context["data"]["worktree_path"], str(wt_path))

    def test_kp_issue_plan_tui_current_context_matches_caller_pane(self) -> None:

        repo = self.fixture_repo()
        wt_path = os.path.realpath(self.worktree_root / repo.name / "KP-9")
        self.stub("herdr", f'''printf '%s\\n' "$*" >> /dev/null
if test "$1 $2" = "workspace list"; then
  printf '{{"result":{{"workspaces":[{{"workspace_id":"wpar","worktree":{{"checkout_path":"{repo}","repo_root":"{repo}","is_linked_worktree":false}}}},{{"workspace_id":"wFS","worktree":{{"checkout_path":"{wt_path}","repo_root":"{repo}","is_linked_worktree":true}}}}]}}}}\\n'
  exit 0
fi
if test "$1 $2" = "worktree create"; then
  prev=""; for a in "$@"; do
    if test "$prev" = "--path"; then
      git -C "{repo}" branch -f KP-9 main >/dev/null 2>&1
      git -C "{repo}" worktree add "$a" KP-9 >/dev/null 2>&1 || mkdir -p "$a"
    fi
    prev="$a"
  done
  printf '{{"result":{{"workspace":{{"workspace_id":"wFS"}}}}}}\\n'; exit 0
fi
if test "$1 $2" = "agent list"; then
  printf '{{"result":{{"agents":[{{"agent":"pi","agent_status":"idle","pane_id":"wFS:p1","workspace_id":"wFS"}}]}}}}\\n'
  exit 0
fi
exit 1''')
        env = self.base_env | {"HERDR_ENV": "1", "HERDR_PANE_ID": "wFS:p1"}
        _, created = self.runtime_result(
            "kp-issue", "worktree-create", "--issue", "KP-9",
            "--base", "main", "--repo", str(repo), env=env, cwd=str(repo),
        )
        self.assertTrue(created["ok"], created)
        self.assertEqual(Path(created["data"]["worktree_path"]).resolve(), Path(wt_path).resolve(), created)
        _, context = self.runtime_result(
            "kp-issue", "planning-context", "--issue", "KP-9",
            "--repo", str(repo), "--workspace", "wFS",
            env=env, cwd=str(wt_path),
        )
        self.assertTrue(context["ok"], context)
        self.assertEqual(context["data"]["context"], "current")
        self.assertEqual(context["data"]["caller_pane_id"], "wFS:p1")

    # ------------------------------------------------------------------
    # kp-issue finish cleanup behavior
    # ------------------------------------------------------------------

    def test_kp_issue_finish_document_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("# kp-issue finish", text)
        arguments = text.split("## Arguments\n", 1)[1].split("\n## Rules", 1)[0]
        self.assertIn(
            "Invocation: `/kp-issue finish [--issue | -i] <issue-key> [--base | -b] <base-branch> [--cancel] [--yes | -y]`",
            arguments,
        )
        definitions, parsing = arguments.split("Parsing rules:", 1)
        self.assertRegex(definitions, r"(?m)^\| `--issue` / `-i`\s+\| always")
        self.assertRegex(definitions, r"(?m)^\| `--base` / `-b`\s+\| only when `--cancel` is NOT given")
        self.assertRegex(definitions, r"(?m)^\| `--yes` / `-y`\s+\| optional flag, takes no value")
        self.assertIn("either `--issue` or `-i`", parsing)
        self.assertIn("either `--base` or `-b`", parsing)
        self.assertIn("If `--issue` or `-i` is missing or has no value", parsing)
        self.assertIn("If `--cancel` is given, `--base` and `-b` are ignored and not required", parsing)
        self.assertIn(
            "If `--cancel` is not given and `--base` or `-b` is missing or has no value",
            parsing,
        )
        self.assertIn("Set `AUTO_YES=true` if either `--yes` or `-y` appears anywhere", parsing)
        self.assertIn("`AUTO_YES=false` if neither appears", parsing)
        self.assertIn("a flag is not a value", parsing)
        self.assertIn("If `--issue` or `-i` is missing or has no value, ask the user for the issue key", parsing)
        self.assertIn("If `--cancel` is given, `--base` and `-b` are ignored and not required", parsing)
        self.assertIn(
            "If `--cancel` is not given and `--base` or `-b` is missing or has no value, ask the user for the base branch",
            parsing,
        )
        self.assertIn("Resolve missing required inputs before starting either workflow, even when `AUTO_YES=true`", parsing)

        preflight = text.split("\n1. Pre-flight:\n", 1)[1].split("\n2. Commit:", 1)[0]
        self.assertIn("**`AUTO_YES=true`**: State the plan and continue without calling `ask_user_question`", preflight)
        self.assertIn("**`AUTO_YES=false`**: Ask with the agent's `ask_user_question` tool as one multiple-choice question", preflight)
        self.assertIn("<skill-directory>/lib/host-runtime", text)
        self.assertIn(".kp-issue-finish.json", text)
        self.assertIn("kp-issue start", text)
        self.assertNotIn("skills/lib/host-runtime", text)
        self.assertIn("Closeout checklist", text)
        self.assertIn("Cancel workflow", text)
        self.assertIn("Merge workflow", text)
        report = text.split("## Closeout report", 1)[1]
        report_header = re.search(r"(?m)^\| # \| Checklist item \| Result \| Verdict \| Evidence \|$", report)
        self.assertIsNotNone(report_header, "closeout report columns must appear in contract order")
        self.assertRegex(
            text,
            r"Every checklist row MUST have exactly one Verdict: `PASS`, `FAIL`, or `FAIL_THEN_PASS`\.",
        )
        pass_rule = "Use `PASS` only when the checklist item succeeds on its first attempt and evidence establishes success."
        reconciled_rule = "Use `FAIL_THEN_PASS` only when the first attempt fails but reconciliation succeeds and establishes final completion."
        fail_rule = "Use `FAIL` when the item does not reach successful final completion, including N/A, unresolved warning, unchanged, failed, incomplete, missing, or evidence that does not establish final success after reconciliation."
        reconciliation_evidence = "its Evidence cell shall state that the first attempt failed and reconciliation subsequently succeeded"
        self.assertIn(pass_rule, text)
        self.assertIn(reconciled_rule, text)
        self.assertIn(fail_rule, text)
        self.assertIn(reconciliation_evidence, text)
        report_rows = [line for line in report.splitlines() if re.match(r"^\| \d+ \|", line)]
        self.assertTrue(report_rows, "closeout report must include checklist row templates")
        for row in report_rows:
            self.assertEqual(row.split("|")[4].strip(), "PASS / FAIL / FAIL_THEN_PASS")
        scrubbed = text.replace(".kp-issue-finish.json", "")
        for legacy in ("kp-issue-start", "kp-issue-finish", "kp-issue-plan", "/skill:kp-issue-start"):
            self.assertNotIn(legacy, scrubbed)
        for legacy_asset in ("skills/kp-issue-start/", "skills/kp-issue-finish/", "../kp-issue-"):
            self.assertNotIn(legacy_asset, text)
        self.assertTrue((SKILLS / "kp-issue" / "lib" / "workspace-id-for-path.sh").is_file())
        report_template = text.split("### Report output format (stable template)\n", 1)[1].split("### Evidence notes", 1)[0]
        self.assertIn("| # | Checklist item | Result | Verdict | Evidence |", report_template)
        self.assertEqual(
            report_template.count("| # | Checklist item | Result | Verdict | Evidence |"),
            1,
        )
        operation_rows = [
            line for line in report_template.splitlines()
            if re.match(r"^\| \d+ \|", line)
        ]
        self.assertTrue(operation_rows)
        for row in operation_rows:
            self.assertEqual(row.count("|"), 6, row)
            self.assertIn("| PASS / FAIL / FAIL_THEN_PASS |", row)
        self.assertIn("set `Verdict` to `PASS` only when the operation succeeds with no warning or other non-success condition", report_template)
        self.assertIn("strict-success operation with `Result` of `Completed` and no warning has `Verdict` set to `PASS`", report_template)
        self.assertIn("Set it to `FAIL` for every other outcome, including warning, failure, incomplete, and N/A", report_template)
        self.assertIn("a successful operation with a warning has `Result` describing its success and `Verdict` set to `FAIL`", report_template)
        self.assertIn("an operation with `Result` of `N/A` also has `Verdict` set to `FAIL`", report_template)

    def test_kp_issue_finish_rebase_uses_supported_skill_calls(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        rebase = text.split("\n3. Rebase:\n", 1)[1].split("\n4. Merge from the main checkout:", 1)[0]
        call_args = "--base <base-branch> --worktree-path <worktree-path>"
        for form in (
            f"Codex: `$wt-rebase {call_args}`",
            f"OpenCode: `@wt-rebase {call_args}`",
            f"Common: `/wt-rebase {call_args}`",
            f"Pi/omp: `/skill:wt-rebase {call_args}`",
        ):
            with self.subTest(form=form):
                self.assertIn(form, rebase)
        self.assertIn("preserving `<base-branch>` and `<worktree-path>` as the exact values", rebase)
        self.assertIn("do not execute `wt-rebase` as a shell command", rebase)
        self.assertNotRegex(rebase, r"(?m)^\s*(?:bash\s+)?wt-rebase\s+--base")
        self.assertNotIn("Run `wt-rebase", rebase)
        self.assertIn("Call the `wt-rebase` skill through the active agent's supported skill mechanism", rebase)
        self.assertIn("This calls the `wt-rebase` skill", rebase)
        self.assertIn("If the session has no separate tool for calling skills", rebase)
        self.assertIn("follow the already loaded `wt-rebase` instructions", rebase)
        self.assertIn("If no supported path can execute", rebase)
        self.assertIn("distinguish it from a call path that was not tried", rebase)
        self.assertIn("Continue independent, safe steps", rebase)

    def test_kp_issue_finish_requires_terminal_status_checklist_verification(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("Terminal-status verification", text)
        self.assertIn("done` or `cancelled`", text)
        self.assertIn("every checklist item", text)
        self.assertIn("unqualified completion", text)

    def test_kp_issue_finish_requires_host_cleanup_absence_verification(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("final checklist item", text)
        self.assertIn("workspace-lookup", text)
        self.assertIn("workspace-close", text)
        self.assertIn("verifies absence", text)
        self.assertIn("not found", text)
        self.assertIn("outside", text)

    def test_kp_issue_finish_distinguishes_untracked_conflicts(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("unrelated untracked", text)
        self.assertIn("would overwrite", text)
        self.assertIn("leave them untouched", text)

    def test_kp_issue_finish_workspace_close_in_tern_is_refused(self) -> None:
        repo = self.fixture_repo()
        completed, closed = self.script_result(
            "kp-issue", "workspace-close", "--issue", "ASK-5", cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(closed["runtime"], "tern")
        self.assertEqual(closed["error"]["code"], "RUNTIME_UNSUPPORTED")

    def test_kp_issue_finish_closes_only_the_issue_workspace_on_tui(self) -> None:
        repo = self.fixture_repo()
        self.script_result(
            "kp-issue", "worktree-create", "--issue", "KP-7",
            "--base", "main", "--repo", str(repo), cwd=str(repo),
        )
        wt_path = os.path.realpath(self.worktree_root / repo.name / "KP-7")
        log = Path(self.temp.name) / "herdr.log"
        self.stub("herdr", f'''printf '%s\\n' "$*" >> "{log}"
if test "$1 $2" = "workspace list"; then
  printf '{{"workspace_id":"w1","worktree":{{"checkout_path":"/decoy/other"}}}}\\n'
  printf '{{"workspace_id":"w2","worktree":{{"checkout_path":"{wt_path}"}}}}\\n'
  exit 0
fi
if test "$1 $2 $3" = "workspace close w2"; then exit 0; fi
exit 1''')
        env = self.base_env | {"HERDR_ENV": "1"}
        _, lookup = self.script_result(
            "kp-issue", "workspace-lookup", "--issue", "KP-7", "--worktree-path", wt_path, env=env, cwd=str(repo),
        )
        self.assertEqual(lookup["data"]["state"], "found")
        _, closed = self.script_result(
            "kp-issue", "workspace-close", "--issue", "KP-7", "--workspace-id", "w2", env=env, cwd=str(repo),
        )
        self.assertTrue(closed["ok"])
        self.assertEqual(closed["data"]["closed"], 1)
        self.assertEqual(closed["data"]["workspace_id"], "w2")
        self.assertIn("workspace close w2", log.read_text())
        self.assertNotIn("workspace close w1", log.read_text())
        _, removed = self.script_result(
            "kp-issue", "worktree-remove", "--issue", "KP-7",
            "--repo", str(repo), cwd=str(repo),
        )
        self.assertTrue(removed["ok"])
        self.assertEqual(removed["data"]["removed"], 1)
        self.assertFalse((self.worktree_root / "KP-7").exists())

    def test_kp_issue_finish_host_failure_does_not_block_git_cleanup_paths(self) -> None:
        # Host binaries failing must produce typed failure envelopes the skill
        # can report, not crash with a non-JSON exit.
        repo = self.fixture_repo()
        self.stub("herdr-app", "exit 0")
        self.stub("hc", 'test "$1" = server && test "$2" = status; exit 0')
        completed, lookup = self.script_result(
            "kp-issue", "workspace-lookup", "--issue", "ASK-5", cwd=str(repo),
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertFalse(lookup["ok"])

    # ------------------------------------------------------------------
    # kp-issue-finish knowledge recording contract
    # ------------------------------------------------------------------

    def test_kp_issue_finish_knowledge_reflects_implementation(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("## Knowledge recording", text)
        self.assertIn("git -C <worktree-path> log --oneline", text)
        self.assertIn("git -C <worktree-path> diff --stat", text)
        self.assertIn("actual implementation", text)
        self.assertIn("never describe the merge, rebase, commit, or cleanup", text)

    def test_kp_issue_finish_knowledge_review_gate_is_pre_approved(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("## Knowledge review gate", text)
        self.assertIn('ask_user_question', text)
        self.assertIn("Approve knowledge", text)
        self.assertIn("Revise knowledge", text)
        self.assertIn("Reject knowledge", text)
        self.assertIn("**`AUTO_YES=true`**", text)
        self.assertIn("show the user the complete draft document", text)
        self.assertIn("without calling `ask_user_question`", text)
        self.assertIn("Record `Approve knowledge` as pre-approved", text)
        self.assertIn("approver: user", text)
        self.assertIn("timestamp", text)
        self.assertIn("selected template", text)
        self.assertIn("scope keywords", text)
        self.assertIn("write the knowledge document without asking", text)
        self.assertIn("**`AUTO_YES=false`**", text)
        interactive_gate = text.split("**`AUTO_YES=false`**", 1)[1].split("## Lessons learned", 1)[0]
        self.assertIn("ask with `ask_user_question`", interactive_gate)
        self.assertIn("for exactly one of: `Approve knowledge`, `Revise knowledge`, `Reject knowledge`", interactive_gate)
        revise_flow = interactive_gate.split("`Revise knowledge`:", 1)[1].split("`Reject knowledge`:", 1)[0]
        self.assertIn("ask for the revisions", revise_flow)
        self.assertLess(revise_flow.index("apply them"), revise_flow.index("show the draft again"))
        self.assertIn("another decision until the user chooses `Approve knowledge` or `Reject knowledge`", revise_flow)
        reject_flow = interactive_gate.split("`Reject knowledge`:", 1)[1].split("`Approve knowledge`:", 1)[0]
        self.assertIn("stop the closure", reject_flow)
        self.assertIn("Do not write the document", reject_flow)
        self.assertIn("do not change the issue status", reject_flow)
        approve_flow = interactive_gate.split("`Approve knowledge`/", 1)[1] if "`Approve knowledge`/" in interactive_gate else interactive_gate
        self.assertIn("separate closure confirmation", interactive_gate)
        self.assertIn("Knowledge review gate", text)
        self.assertIn("| 6 | Knowledge |", text)
        self.assertIn("recorded `Approve knowledge` decision", text)
        self.assertIn("a separate closure confirmation", text)
        merge_step_52 = text.split("## Merge workflow", 1)[1].split("### Report output format", 1)[0]
        merge_step_52 = next(line for line in merge_step_52.splitlines() if line.lstrip().startswith("2. Gather the implementation evidence"))
        self.assertIn("`AUTO_YES=true`", merge_step_52)
        auto_merge = merge_step_52.split("`AUTO_YES=true`", 1)[1].split("`AUTO_YES=false`", 1)[0]
        self.assertIn("record `Approve knowledge` as pre-approved", auto_merge)
        self.assertIn("write the knowledge document without asking", auto_merge)
        self.assertNotIn("ask_user_question", auto_merge)
        self.assertIn("`AUTO_YES=false`", merge_step_52)
        interactive_merge = merge_step_52.split("`AUTO_YES=false`", 1)[1]
        self.assertIn("ask_user_question", interactive_merge)
        self.assertIn("separate closure confirmation", interactive_merge)
        self.assertIn("Reject knowledge", interactive_merge)
        self.assertIn("stop without writing", interactive_merge)
        self.assertLess(interactive_merge.index("Reject knowledge"), interactive_merge.index("stop without writing"))

    def test_kp_issue_finish_auto_yes_closure_preapproval_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        rules = text.split("## Rules", 1)[1].split("## Closeout checklist", 1)[0]
        rule_11 = next(line for line in rules.splitlines() if line.startswith("11."))
        rule_6 = next(line for line in rules.splitlines() if line.startswith("6."))
        self.assertIn("`AUTO_YES=true`", rule_11)
        self.assertIn("recorded pre-approval", rule_11)
        self.assertIn("closure confirmation", rule_11)

        merge = text.split("## Merge workflow", 1)[1].split("### Report output format", 1)[0]
        step_8 = next(line for line in merge.splitlines() if line.startswith("8. Close the issue"))
        self.assertIn("`AUTO_YES=true`", step_8)
        self.assertIn("Approved before closing issue", step_8)
        self.assertIn("issue key", step_8)
        self.assertIn("timestamp", step_8)
        self.assertLess(step_8.index("record"), step_8.index("kanpal_update_issue"))
        auto_close = step_8.split("`AUTO_YES=true`", 1)[1].split("`AUTO_YES=false`", 1)[0]
        self.assertIn("do not call `ask_user_question`", auto_close)
        self.assertIn("`AUTO_YES=false`", step_8)
        self.assertIn("separate closure confirmation", step_8)
        self.assertIn("ask_user_question", step_8)
        knowledge_step = next(line.strip() for line in merge.splitlines() if line.strip().startswith("2. Gather the implementation evidence"))
        interactive_knowledge = knowledge_step.split("`AUTO_YES=false`", 1)[1]
        self.assertIn("After interactive approval, ask the separate closure confirmation", interactive_knowledge)
        self.assertIn("If the current directory is not inside a git repo, ask the user for the repo path", text)

        report = text.split("### Report output format", 1)[1]
        row_7 = next(line for line in report.splitlines() if line.startswith("| 7 | Knowledge review gate |"))
        self.assertIn("pre-approved", row_7)
        self.assertIn("issue key", row_7)
        self.assertIn("timestamp", row_7)
        self.assertIn("separate closure confirmation", row_7)

        for unsafe in (
            "unstaged or untracked changes",
            "unresolvable conflict",
            "cannot be fast-forwarded",
            "Staged or modified tracked files",
            "git refuses",
            "unknown",
        ):
            self.assertIn(unsafe, text)
        self.assertIn("NEVER force-push", rule_6)
        self.assertIn("force-merge", rule_6)
        self.assertIn("force-remove a worktree", rule_6)
        self.assertIn("force-delete a branch", rule_6)
        self.assertIn("auto-abort a rebase", rule_6)
        self.assertIn("only skips confirmation prompts", rule_11)

    def test_kp_issue_finish_report_output_is_terminal_only(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertNotIn("--closeout-report", text)
        self.assertNotIn("closeout_report_enabled", text)
        self.assertIn(".kp-issue-finish.json", text)
        self.assertIn("NEVER create any report file", text)
        self.assertIn("No `CLOSEOUT_REPORT.md` file is written", text)
        self.assertIn("Do not create or reference `CLOSEOUT_REPORT.md`", text)

    def test_kp_issue_finish_scope_detection_selects_template(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("## Issue scope detection", text)
        self.assertIn("keyword", text.lower())
        self.assertIn("template", text)
        self.assertIn("`generic` template", text)
        self.assertIn("override", text)

    def test_kp_issue_finish_lessons_learned_saved_to_project_memory(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "finish.md").read_text()
        self.assertIn("## Lessons learned", text)
        self.assertIn("memory_add", text)
        self.assertIn('target: "project"', text)
        self.assertIn("lessons-learned", text)
        self.assertIn("append-only", text)
        self.assertIn("warn", text.lower())

    def test_kp_issue_dependency_reference_lists_memory_tools(self) -> None:
        text = (ROOT / "docs" / "skill-dependencies.md").read_text()
        row = next(line for line in text.splitlines() if line.startswith("| `kp-issue` |"))
        self.assertIn("`memory_add`", row)
        self.assertIn("`memory_search`", row)
        section = text.split("### kp-issue\n", 1)[1].split("### kp-project-new", 1)[0]
        self.assertIn("memory_add", section)
        self.assertIn("lessons-learned", section)

    # ------------------------------------------------------------------
    # kp-issue rename: commands/rename.md contract and script wrapper
    # ------------------------------------------------------------------

    def test_kp_issue_rename_skill_document_contract(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "rename.md").read_text()
        self.assertIn(
            "Invocation: `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`",
            text,
        )
        self.assertIn("--spec <folder>", text)
        self.assertIn("--repo <path>", text)
        self.assertIn("bash <skill-directory>/lib/host-runtime", text)
        self.assertIn("## Pre-flight verification", text)
        self.assertIn("## Spec folder location", text)
        self.assertIn("## Verification checklist", text)
        self.assertIn("## Report", text)
        self.assertIn("normal issue work stays in `kp-issue start` and issue closeout stays in `kp-issue finish`", text)
        self.assertNotIn("kp-issue-start", text)
        self.assertNotIn("kp-issue-finish", text)
        self.assertIn("## Rename report — <old-key> -> <new-key>", text)
        self.assertIn("| Check | Result | Evidence |", text)
        self.assertIn("python3 -m unittest discover -s tests -p 'test_*.py'", text)
        self.assertTrue((SKILLS / "kp-issue" / "lib" / "host-runtime").is_file())
        self.assertTrue((SKILLS / "kp-issue" / "lib" / "host-runtime.sh").is_file())

    def test_kp_issue_rename_skill_document_stop_conditions(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "rename.md").read_text()
        # Missing --from/--to key must never be guessed.
        self.assertIn("stop immediately with a report naming the missing argument", text)
        # New key must exist in Kanpal before any mutation.
        self.assertIn("kanpal_get_issue", text)
        self.assertIn("When the issue is not found or the call fails, stop with a report naming `<new-key>`", text)
        # Local old-key artifacts missing or disagreeing with Kanpal.
        self.assertIn("At least one of these MUST be true", text)
        self.assertIn("Kanpal and the local artifacts disagree", text)
        # Missing vendored adapter and unknown runtime.
        self.assertIn("STOP: missing adapter", text)
        self.assertIn("a missing adapter is a stop condition", text)
        self.assertIn('runtime: "unknown"', text)
        self.assertIn("DETECT_FAILED", text)
        # Spec folder ambiguity stops and asks the operator.
        self.assertIn("Zero matches: stop and ask the operator", text)
        self.assertIn("Multiple matches: stop and ask the operator", text)

    def test_kp_issue_rename_skill_document_non_goals(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "rename.md").read_text()
        self.assertIn("NEVER rewrite commit messages or git history", text)
        self.assertIn("NEVER renumber other stale issue keys repo-wide", text)
        self.assertIn(
            "NEVER edit Kanpal issue descriptions unless the operator explicitly asks for that edit",
            text,
        )

    def test_kp_issue_rename_skill_document_has_no_direct_host_invocations(self) -> None:
        text = (SKILLS / "kp-issue" / "commands" / "rename.md").read_text()
        self.assertIsNone(re.search(r"herdr (workspace|pane|tab|worktree|agent)\b", text))
        self.assertIsNone(re.search(r"hc (ls|run|server|kill)\b", text))

    def test_kp_issue_rename_wrapper_routes_new_ops_to_runtime_adapter(self) -> None:
        repo = self.fixture_repo()
        rejection = "use ../lib/host-runtime for host lifecycle operations"
        completed, result = self.script_result(
            "kp-issue", "workspace-get", "--workspace-id", "w1", cwd=str(repo),
        )
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["op"], "workspace-get")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")
        completed, result = self.script_result(
            "kp-issue", "workspace-rename", "--workspace-id", "w1",
            "--label", "ASK-30", cwd=str(repo),
        )
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["runtime"], "tern")
        self.assertEqual(result["op"], "workspace-rename")
        self.assertEqual(result["error"]["code"], "RUNTIME_UNSUPPORTED")
        # The wrapper must hand worktree-rename to the adapter; the adapter's
        # own missing-argument error proves it was not rejected by the wrapper.
        completed, result = self.script_result("kp-issue", "worktree-rename", cwd=str(repo))
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(result["op"], "worktree-rename")
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        self.assertIn("missing required arguments", result["error"]["message"])
        self.assertNotIn(rejection, result["error"]["message"])

    def test_kp_issue_rename_wrapper_rejects_unknown_op(self) -> None:
        completed, result = self.script_result("kp-issue", "bogus")
        self.assertNotEqual(completed.returncode, 0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["op"], "bogus")
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        message = result["error"]["message"]
        self.assertIn("use ../lib/host-runtime for host lifecycle operations", message)
        for op in (
            "detect",
            "worktree-lookup",
            "worktree-rename",
            "workspace-get",
            "workspace-rename",
            "workspace-close",
            "workspace-lookup",
        ):
            self.assertIn(op, message)

    def test_kp_issue_rename_wrapper_still_accepts_existing_ops(self) -> None:
        repo = self.fixture_repo()
        completed, detected = self.script_result("kp-issue", "detect", cwd=str(repo))
        self.assertEqual(completed.returncode, 0)
        self.assertTrue(detected["ok"])
        self.assertEqual(detected["runtime"], "tern")
        self.assertEqual(detected["op"], "detect")


    # ------------------------------------------------------------------
    # kp-issue: dispatcher entrypoint (self-contained, routes internally)
    # ------------------------------------------------------------------

    def test_kp_issue_dispatcher_routes_to_internal_command_files(self) -> None:
        text = (SKILLS / "kp-issue" / "SKILL.md").read_text()
        frontmatter = self.frontmatter_block(text)
        self.assertIn("name: kp-issue", frontmatter)
        self.assertIn("license: MIT", frontmatter)
        self.assertIn("/kp-issue <command> <inputs>", frontmatter)
        for command in ("new", "plan", "start", "finish", "rename"):
            self.assertIn(command, frontmatter)

        routing = self.md_section(text, "Routing")
        pairs = re.findall(
            r"^\| `([a-z]+)`\s*\|\s*`([^`]+)`\s*\|$", routing, re.M
        )
        self.assertEqual(
            pairs,
            [
                ("new", "<skill-directory>/commands/new.md"),
                ("plan", "<skill-directory>/commands/plan.md"),
                ("start", "<skill-directory>/commands/start.md"),
                ("finish", "<skill-directory>/commands/finish.md"),
                ("rename", "<skill-directory>/commands/rename.md"),
            ],
        )
        # Routing must not refer to other skill files.
        self.assertNotIn("../kp-issue-", routing)
        self.assertNotIn("kp-issue-", routing.replace("kp-issue`", ""))
        for command in ("new", "plan", "start", "finish", "rename"):
            command_file = SKILLS / "kp-issue" / "commands" / f"{command}.md"
            self.assertTrue(command_file.is_file(), f"missing {command_file}")
            self.assertGreater(len(command_file.read_text().strip()), 0)
        self.assertIn("first positional token", text)

        rejection_index = text.index("## Rejection")
        routing_index = text.index("## Routing")
        self.assertLess(rejection_index, routing_index)
        self.assertIn("BEFORE reading any file", self.md_section(text, "Rejection: missing or unknown command"))

    def test_kp_issue_bundles_own_runtime_and_scripts(self) -> None:
        for rel in (
            "lib/host-runtime",
            "lib/host-runtime.sh",
            "lib/workspace-id-for-path.sh",
            "scripts/script.sh",
            "scripts/zx-import.sh",
        ):
            self.assertTrue((SKILLS / "kp-issue" / rel).is_file(), f"missing kp-issue/{rel}")
        self.assertTrue((SKILLS / "lib" / "host-runtime").is_file())

    def test_legacy_kp_issue_skills_are_uninstalled_and_absent(self) -> None:
        legacy_skills = (
            "kp-issue-new",
            "kp-issue-plan",
            "kp-issue-start",
            "kp-issue-finish",
            "kp-issue-rename",
        )
        states = dict(self.local_config_skills())
        for skill in legacy_skills:
            with self.subTest(skill=skill):
                self.assertEqual(states.get(skill), "uninstalled")
                self.assertFalse((SKILLS / skill).exists(), f"uninstalled skill remains: {skill}")

    def test_kp_issue_works_without_legacy_skill_directories(self) -> None:
        copied = Path(self.temp.name) / "skills" / "kp-issue"
        shutil.copytree(SKILLS / "kp-issue", copied)
        for command in ("new", "plan", "start", "finish", "rename"):
            command_file = copied / "commands" / f"{command}.md"
            self.assertTrue(command_file.is_file(), f"missing {command_file}")
            self.assertGreater(len(command_file.read_text().strip()), 0)
        child_env = {
            key: value
            for key, value in self.base_env.items()
            if key
            not in {
                "TERM_PROGRAM",
                "TERN_PANE",
                "TERN_EXE",
                "HC_TERMINAL_ID",
                "HC_TERMINAL_SOCKET",
            }
        }
        completed = subprocess.run(
            ["bash", str(copied / "scripts" / "script.sh"), "detect"],
            text=True,
            capture_output=True,
            env=child_env,
            cwd=str(copied),
            check=False,
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(len(completed.stdout.splitlines()), 1)
        result = json.loads(completed.stdout)
        self.assertFalse(result["ok"])
        self.assertEqual(result["op"], "detect")
        self.assertEqual(result["runtime"], "unknown")
        self.assertEqual(result["error"]["code"], "DETECT_FAILED")

    def test_kp_issue_wrapper_accepts_union_ops_and_rejects_unknown(self) -> None:
        completed, result = self.script_result("kp-issue", "bogus")
        self.assertNotEqual(completed.returncode, 0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "INVALID_ARGS")
        message = result["error"]["message"]
        self.assertIn("use ../lib/host-runtime for host lifecycle operations", message)
        ops = (
            "detect", "worktree-create", "worktree-lookup", "worktree-remove",
            "worktree-rename", "agent-start", "agent-prompt", "workspace-get",
            "workspace-lookup", "workspace-rename", "workspace-close",
        )
        for op in ops:
            self.assertIn(op, message)
        completed, detected = self.script_result("kp-issue", "detect")
        self.assertEqual(completed.returncode, 0)
        self.assertTrue(detected["ok"])
        self.assertEqual(detected["op"], "detect")

    def test_kp_issue_config_registers_skill_and_dependency_doc_documents_it(self) -> None:
        entries = self.local_config_skills()
        self.assertIn(("kp-issue", "installed"), entries)
        doc = self.dependency_doc()
        matrix = self.md_section(doc, "1. Summary matrix")
        self.assertIn("| `kp-issue` |", matrix)
        self.md_subsection(doc, "kp-issue")

    # ------------------------------------------------------------------
    # wt-github-pr: static contract of the skill instructions
    # ------------------------------------------------------------------

    def wt_github_pr_text(self) -> str:
        path = SKILLS / "wt-github-pr" / "SKILL.md"
        self.assertTrue(path.is_file(), f"missing skill file: {path}")
        return path.read_text()

    def frontmatter_block(self, text: str) -> str:
        self.assertTrue(text.startswith("---\n"), "missing frontmatter opener")
        closing = text.find("\n---\n", 4)
        self.assertNotEqual(closing, -1, "missing frontmatter closer")
        return text[4:closing]

    def frontmatter_keys(self, text: str) -> list[str]:
        return [
            line.split(":", 1)[0]
            for line in self.frontmatter_block(text).splitlines()
            if line and not line[0].isspace()
        ]

    def md_section(self, text: str, heading: str) -> str:
        match = re.search(rf"^## {re.escape(heading)}[ \t]*$", text, re.M)
        self.assertIsNotNone(match, f"missing section heading: {heading}")
        rest = text[match.end():]
        next_section = re.search(r"^## ", rest, re.M)
        return rest[: next_section.start()] if next_section else rest

    def md_without_section(self, text: str, heading: str) -> str:
        match = re.search(rf"^## {re.escape(heading)}[ \t]*$", text, re.M)
        self.assertIsNotNone(match, f"missing section heading: {heading}")
        rest = text[match.end():]
        next_section = re.search(r"^## ", rest, re.M)
        end = match.end() + next_section.start() if next_section else len(text)
        return text[: match.start()] + text[end:]

    def workflow_step(self, workflow: str, number: int) -> str:
        match = re.search(rf"^### {number}\. .+$", workflow, re.M)
        self.assertIsNotNone(match, f"missing workflow step {number}")
        rest = workflow[match.end():]
        next_step = re.search(r"^### \d+\. ", rest, re.M)
        return rest[: next_step.start()] if next_step else rest

    def md_subsection(self, text: str, heading: str) -> str:
        match = re.search(rf"^### {re.escape(heading)}[ \t]*$", text, re.M)
        self.assertIsNotNone(match, f"missing subsection heading: {heading}")
        rest = text[match.end():]
        next_heading = re.search(r"^#{2,3} ", rest, re.M)
        return rest[: next_heading.start()] if next_heading else rest

    def dependency_doc(self) -> str:
        path = ROOT / "docs" / "skill-dependencies.md"
        self.assertTrue(path.is_file(), f"missing dependency document: {path}")
        return path.read_text()

    def skill_inventory_order(self) -> list[str]:
        # `ls skills/` order, excluding the shared non-skill `lib/` directory.
        return sorted(path.name for path in SKILLS.iterdir() if path.is_dir() and path.name != "lib")

    def local_config_skills(self) -> list[tuple[str, str | None]]:
        config = (ROOT / "config.yaml").read_text()
        lines = config.splitlines()
        try:
            start = lines.index("  - repo: ./") + 1
        except ValueError:
            self.fail("missing local repository block: '  - repo: ./'")
        entries: list[list[str | None]] = []
        current: list[str | None] | None = None
        for line in lines[start:]:
            if line.startswith("  - ") or (line and not line.startswith(" ")):
                break
            name_match = re.match(r"^      - name: (\S+)$", line)
            if name_match:
                current = [name_match.group(1), None]
                entries.append(current)
                continue
            state_match = re.match(r"^        state: (\S+)$", line)
            if state_match and current is not None:
                current[1] = state_match.group(1)
        return [(name, state) for name, state in entries if name is not None]

    def test_wt_github_pr_frontmatter_arguments_and_validation_stops(self) -> None:
        text = self.wt_github_pr_text()
        frontmatter = self.frontmatter_block(text)

        # 1.1 presence, frontmatter identity, and key order parity with siblings
        keys = self.frontmatter_keys(text)
        self.assertEqual(keys, ["name", "description", "license"])
        for sibling in ("wt-commit", "wt-rebase"):
            sibling_text = (SKILLS / sibling / "SKILL.md").read_text()
            self.assertEqual(keys, self.frontmatter_keys(sibling_text))
        self.assertIn("name: wt-github-pr", frontmatter)
        self.assertIn("license: MIT", frontmatter)
        description_match = re.search(r"^description: .+$", frontmatter, re.M)
        self.assertIsNotNone(description_match)
        description = description_match.group(0)
        self.assertIn(
            "/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>",
            description,
        )
        self.assertIn("invoked as", description.lower())
        self.assertIn("sync a branch", description)
        self.assertIn("GitHub pull request", description)

        # 1.2 argument tokens, both flag forms
        arguments = self.md_section(text, "Arguments")
        for token in (
            "`--head-branch`",
            "`-h <head-branch>`",
            "`--head-branch=<head-branch>`",
            "`--base-branch`",
            "`-b <base-branch>`",
            "`--base-branch=<base-branch>`",
            "`--flag value`",
            "`--flag=value`",
        ):
            self.assertIn(token, arguments)

        # 1.3 input meanings
        self.assertIn("the remote branch name of the pull request", arguments)
        self.assertIn("the base branch of the pull request", arguments)
        self.assertIn("The current local branch may differ from `head-branch`", arguments)

        # 1.4 missing/empty input reports usage and aborts without state changes
        self.assertIn(
            "Missing `--head-branch` or `--base-branch`, or a flag with no value (empty)",
            arguments,
        )
        self.assertIn("report the missing input with usage guidance", arguments)
        self.assertIn(
            "/wt-github-pr --head-branch <head-branch> --base-branch <base-branch>",
            arguments,
        )
        self.assertIn(
            "abort without running any `git` or `gh` operation that changes state",
            arguments,
        )

        # 1.5 equal head/base stops before sync or PR
        self.assertIn("`head-branch` equal to `base-branch`", arguments)
        self.assertIn(
            "report the conflict and stop before syncing or opening a pull request",
            arguments,
        )

        # 1.6 base-ref resolution stops when unresolvable
        self.assertIn("`git rev-parse --verify --quiet <base-branch>^{commit}`", arguments)
        self.assertIn(
            "`git rev-parse --verify --quiet origin/<base-branch>^{commit}`",
            arguments,
        )
        self.assertIn(
            "if neither resolves → report it and stop before syncing or opening a pull request",
            arguments,
        )

        # The same validation stops are applied as workflow step 2
        workflow = self.md_section(text, "Workflow")
        step_two = self.workflow_step(workflow, 2)
        self.assertIn("Missing or empty `--head-branch` or `--base-branch`", step_two)
        self.assertIn("abort before any state-changing `git` or `gh` operation", step_two)
        self.assertIn("`head-branch` equal to `base-branch` → report the conflict and stop", step_two)
        self.assertIn("if neither resolves → report it and stop", step_two)

    def test_wt_github_pr_checks_gh_prerequisite_before_arguments(self) -> None:
        text = self.wt_github_pr_text()
        prerequisite = self.md_section(text, "Prerequisite")
        workflow = self.md_section(text, "Workflow")

        # 2.1 gh CLI documented as a prerequisite
        self.assertIn("`gh` CLI (`https://cli.github.com/`)", prerequisite)
        self.assertIn("`command -v gh`", prerequisite)

        # 2.3 missing gh reports, asks for a manual install, and stops immediately
        self.assertIn("ask the user to install `gh` manually", prerequisite)
        self.assertIn("stop immediately", prerequisite)
        self.assertIn("Run no other workflow step", prerequisite)
        self.assertIn(
            "no argument validation, no commit gate, no sync, and no pull request creation",
            prerequisite,
        )

        # 2.2 the gh check is workflow step 1, before argument validation.
        # Index order is scoped to the workflow body: the frontmatter
        # description also contains the invocation string with both flags.
        headings = re.findall(r"^### \d+\. (.+)$", workflow, re.M)
        self.assertGreaterEqual(len(headings), 2)
        self.assertIn("gh", headings[0])
        self.assertIn("arguments", headings[1].lower())
        gh_check = workflow.index("command -v gh")
        step_two = workflow.index("### 2.")
        argument_token = workflow.index("--head-branch")
        self.assertLess(workflow.index("### 1."), gh_check)
        self.assertLess(gh_check, step_two)
        self.assertLess(gh_check, argument_token)

        step_one = self.workflow_step(workflow, 1)
        self.assertIn("command -v gh", step_one)
        self.assertIn("ask the user to install `gh` manually", step_one)
        self.assertIn("stop immediately", step_one)
        self.assertIn("Do not run step 2 or any later step", step_one)
        self.assertIn(
            "no argument validation, no commit gate, no sync, and no pull request",
            step_one,
        )

    def test_wt_github_pr_commit_gate_contract(self) -> None:
        text = self.wt_github_pr_text()
        workflow = self.md_section(text, "Workflow")
        gate = self.workflow_step(workflow, 3)

        # 3.1 definition of an empty branch
        self.assertIn('"no commit belongs to the worktree"', gate)
        self.assertIn("commit count being `0`", gate)
        self.assertIn("git rev-list --count <base-ref>..HEAD", gate)
        self.assertIn("git status --porcelain", gate)

        # 3.2 clean empty worktree stops
        self.assertIn("clean worktree, nothing to commit", gate)
        self.assertIn("report that the worktree has no commit and no uncommitted changes", gate)
        self.assertIn("stop immediately without syncing or opening a pull request", gate)

        # 3.3 one radio ask_user_question with the exact question shape
        self.assertIn("exactly one `ask_user_question` question of type `radio`", gate)
        question_match = re.search(r"```json\n(.*?)```", gate, re.S)
        self.assertIsNotNone(question_match, "missing ask_user_question JSON block")
        question = json.loads(question_match.group(1))
        self.assertEqual(question.get("type"), "radio")
        self.assertEqual(question.get("options"), ["Yes", "No"])
        self.assertIs(question.get("allowOther"), False)
        self.assertNotIn("default", question)
        self.assertIn("wt-commit", question.get("question", ""))
        self.assertIn('exactly two options, `"Yes"` and `"No"`', gate)
        self.assertIn("sets `allowOther: false`", gate)
        self.assertIn("omits `default`", gate)
        self.assertIn("Ask it once", gate)

        # 3.4 "Yes" invokes wt-commit and re-evaluates the gate
        self.assertIn('**`"Yes"`** → invoke the sibling skill `wt-commit`', gate)
        self.assertIn("re-evaluate the commit gate", gate)

        # 3.5 "No" / cancelled / unanswered / invalid / failed aborts with no side effects
        self.assertIn('**`"No"`, cancelled, unanswered, invalid, or failed question**', gate)
        self.assertIn("abort immediately with no side effects", gate)
        self.assertIn("no commit, no push, and no pull request", gate)
        self.assertIn("do not sync and do not ask again", gate)

        # 3.6 commits present skip the gate
        self.assertIn("Count greater than 0", gate)
        self.assertIn("skip the gate and continue to step 4", gate)
        self.assertIn("Do not ask the auto-commit question", gate)

        # 3.7 wt-commit failure and post-wt-commit re-check stop
        self.assertIn("**The `wt-commit` invocation fails**", gate)
        self.assertIn(
            "report the failure and stop without syncing or opening a pull request",
            gate,
        )
        self.assertIn("**Re-check: `git rev-list --count <base-ref>..HEAD` is still 0**", gate)
        self.assertIn("the count is still `0` after `wt-commit` returned", gate)
        self.assertIn(
            "report that no commit was created and stop without syncing or opening a pull request",
            gate,
        )

    def test_wt_github_pr_sync_and_push_paths(self) -> None:
        text = self.wt_github_pr_text()
        workflow = self.md_section(text, "Workflow")
        sync = self.workflow_step(workflow, 4)

        # 4.1 remote head absent -> creation push
        self.assertIn("git ls-remote --heads origin <head-branch>", sync)
        self.assertIn("creation push", sync)
        self.assertIn("git push origin HEAD:refs/heads/<head-branch>", sync)

        # 4.2 remote head present -> fetch, integrate, push
        self.assertIn("git fetch origin <head-branch>", sync)
        self.assertIn("git merge-base --is-ancestor origin/<head-branch> HEAD", sync)
        self.assertIn("git rebase origin/<head-branch>", sync)
        self.assertIn("git push --force-with-lease origin HEAD:refs/heads/<head-branch>", sync)
        self.assertLess(
            sync.index("git ls-remote --heads origin <head-branch>"),
            sync.index("git push origin HEAD:refs/heads/<head-branch>"),
        )
        self.assertLess(
            sync.index("git fetch origin <head-branch>"),
            sync.index("git merge-base --is-ancestor origin/<head-branch> HEAD"),
        )
        self.assertLess(
            sync.index("git merge-base --is-ancestor origin/<head-branch> HEAD"),
            sync.index("git rebase origin/<head-branch>"),
        )
        self.assertLess(
            sync.index("git rebase origin/<head-branch>"),
            sync.index("git push --force-with-lease origin HEAD:refs/heads/<head-branch>"),
        )

        # 4.3 plain push on fast-forward, lease-guarded only on the rebase path
        self.assertIn("so the push fast-forwards", sync)
        self.assertIn("plain push, with no history rewrite", sync)
        self.assertIn("lease-guarded push", sync)
        self.assertIn("belongs to this rebase path only", sync)
        self.assertIn("never the creation push", sync)
        self.assertIn("never runs when `git merge-base --is-ancestor` already succeeded", sync)

        # 4.5 fetch, rebase, or push failure stops and reports
        self.assertIn("**Failure stop.**", sync)
        self.assertIn("`git fetch origin <head-branch>` fails", sync)
        self.assertIn("`git rebase origin/<head-branch>` conflicts or fails", sync)
        self.assertIn("**The push fails**", sync)
        self.assertIn("show `git status`", sync)
        self.assertIn("report the failing operation", sync)
        self.assertIn("without aborting the conflicted rebase", sync)
        self.assertIn("without resetting", sync)
        self.assertIn("without opening a pull request", sync)

    def test_wt_github_pr_creates_pull_request_non_interactively(self) -> None:
        text = self.wt_github_pr_text()
        workflow = self.md_section(text, "Workflow")
        pr = self.workflow_step(workflow, 5)

        # 5.1 gh pr create with explicit head/base/title/body flags
        self.assertIn(
            'gh pr create --head <head-branch> --base <base-branch> --title "<title>" --body-file - <<\'EOF\'',
            pr,
        )
        for flag in ("--head", "--base", "--title", "--body-file -"):
            self.assertIn(flag, pr)

        # 5.2 title derivation from the branch commits
        self.assertIn("git log --format=%s <base-ref>..HEAD", pr)
        self.assertIn("Exactly one commit", pr)
        self.assertIn("subject as-is", pr)
        self.assertIn("Multiple commits", pr)
        self.assertIn("Conventional Commits title", pr)
        self.assertIn("`<type>(<scope>): <summary>`", pr)

        # 5.3, 5.7-5.9 description contract: clear structure, evidence, and honest fallback
        self.assertRegex(pr, r"(?i)\bsummary\b")
        self.assertRegex(pr, r"(?i)\b(?:relevant|meaningful)\b.{0,100}\b(?:change details|changes|details)\b")
        self.assertIn("git log --format=%s <base-ref>..HEAD", pr)
        self.assertIn("git diff --stat <base-ref>..HEAD", pr)
        self.assertRegex(
            pr,
            r"(?is)(?:factual (?:claims|statements)|claims|statements).{0,180}"
            r"(?:ground|based|supported).{0,180}(?:commit|diff).{0,180}(?:diff|commit)",
        )
        self.assertRegex(pr, r"(?i)verification.{0,120}(?:evidence|supported)")
        self.assertRegex(pr, r"(?i)unrun.{0,100}(?:not|never|must not).{0,60}passing")
        self.assertRegex(pr, r"(?i)(?:little|unclear|empty).{0,120}(?:source|material)")
        self.assertRegex(pr, r"(?i)minimal.{0,100}(?:usable|useful)")
        self.assertRegex(pr, r"(?i)(?:without|no).{0,80}(?:fabricat|invent).{0,80}(?:claim|detail)")
        self.assertRegex(pr, r"(?i)(?:without|no).{0,80}filler")

        # 5.4 non-interactive guarantee
        self.assertIn("pipe the body through stdin with a heredoc", pr)
        self.assertIn("never opens an editor or prompts", pr)
        self.assertIn("**Non-interactive guarantee.**", pr)
        self.assertIn("No workflow step may leave `gh` or `git` waiting on interactive input", pr)
        self.assertIn("explicit non-interactive arguments", pr)
        self.assertIn("no prompt, editor, template chooser, or confirmation can appear", pr)

        # 5.5 report the resulting pull request URL
        self.assertIn("**Report the URL.**", pr)
        self.assertIn("report the pull request URL printed by `gh`", pr)

        # 5.6 failure is reported verbatim, with no blind retry and no success claim
        self.assertIn("If `gh pr create` fails, report the error output verbatim and stop.", pr)
        self.assertIn("Do not retry blindly", pr)
        self.assertIn("do not claim that the pull request was created", pr)

    def test_wt_github_pr_safety_rules_and_prohibition_scope(self) -> None:
        text = self.wt_github_pr_text()
        safety = self.md_section(text, "Safety rules")
        outside = self.md_without_section(text, "Safety rules")

        # Safety rules block states every prohibition and scope boundary
        self.assertIn(
            "No workflow step may present any prohibited command below as an allowed invocation.",
            safety,
        )
        self.assertIn("Never run a bare `git push --force` or `-f`", safety)
        self.assertIn("`git push --force-with-lease origin HEAD:refs/heads/<head-branch>`", safety)
        self.assertIn("Never push to, or otherwise modify, the base branch", safety)
        self.assertIn("Never run `git reset --hard`", safety)
        self.assertIn("Use the `gh` CLI only. Never invoke the `gh-axi` skill.", safety)
        self.assertIn("GitHub hosting only", safety)
        self.assertIn("GitLab or Bitbucket", safety)
        self.assertIn("Never perform automatic pull request review, merge, or issue linking.", safety)
        self.assertIn("No edits to other local skills", safety)
        self.assertIn("never edit `wt-commit`, `wt-rebase`", safety)
        self.assertIn("it is never modified", safety)

        # 4.4 no workflow step allows an unguarded force push (lease form is allowed)
        self.assertIsNone(
            re.search(r"git\s+push[^\n]*--force(?!-with-lease)", outside),
            "unguarded --force push is allowed outside the Safety rules block",
        )
        self.assertIsNone(
            re.search(r"git\s+push\s+-f\b", outside),
            "unguarded -f push is allowed outside the Safety rules block",
        )
        self.assertIn("git push --force-with-lease origin HEAD:refs/heads/<head-branch>", outside)

        # 4.6 no workflow step pushes to the base branch
        push_lines = [line for line in outside.splitlines() if re.search(r"\bgit\s+push\b", line)]
        self.assertTrue(push_lines, "expected push commands in the workflow body")
        for line in push_lines:
            self.assertIn("HEAD:refs/heads/<head-branch>", line)
            self.assertNotIn("<base-branch>", line)
        self.assertIn("no step pushes to or modifies `base-branch`", outside)

        # No workflow step allows git reset --hard
        self.assertIsNone(re.search(r"git\s+reset\s+--hard", outside))

        # 6.2 no workflow step invokes gh-axi
        self.assertIsNone(re.search(r"gh-axi", outside))

        # 6.3 no workflow step handles non-GitHub hosts
        self.assertIsNone(re.search(r"(?i)gitlab|bitbucket", outside))

        # 6.1 no workflow step edits another local skill
        self.assertIsNone(
            re.search(
                r"(?i)\b(?:edit|modify|write|patch)\b[^\n]*\bwt-(?:commit|rebase)\b",
                outside,
            ),
        )
        self.assertIsNone(re.search(r"skills/wt-(?:commit|rebase)", outside))

    # ------------------------------------------------------------------
    # wt-github-pr: registration and dependency documentation parity
    # ------------------------------------------------------------------

    def test_wt_github_pr_config_registers_local_skill_in_order(self) -> None:
        entries = self.local_config_skills()
        names = [name for name, _ in entries]
        self.assertIn("wt-github-pr", names, "wt-github-pr missing from the local repo block")
        index = names.index("wt-github-pr")
        self.assertEqual(dict(entries)["wt-github-pr"], "installed")
        self.assertGreater(index, 0, "wt-github-pr has no preceding wt-commit entry")
        self.assertLess(index, len(names) - 1, "wt-github-pr has no following wt-rebase entry")
        self.assertEqual(names[index - 1], "wt-commit")
        self.assertEqual(names[index + 1], "wt-rebase")

    def test_wt_github_pr_dependency_doc_inventory_order_parity(self) -> None:
        doc = self.dependency_doc()
        expected = self.skill_inventory_order()
        self.assertEqual(len(expected), 14)

        matrix = self.md_section(doc, "1. Summary matrix")
        matrix_rows = re.findall(r"^\| `([^`]+)` \|", matrix, re.M)
        self.assertEqual(matrix_rows, expected)
        for row in (
            "| `design-principles` | — none | — none | — none | — none | — none |",
            "| `empirical-research` | — none | `design-principles` (optional), `project-goals` (optional), installed repo skills (optional) | — none | — none | — none |",
            "| `project-goals` | — none | — none | — none | — none | — none |",
            "| `wt-github-pr` | — none | `wt-commit` (required) | `git` (required), `gh` (required) | — none | — none |",
        ):
            self.assertIn(row, matrix.splitlines())

        reference = self.md_section(doc, "3. Per-skill reference")
        headings = re.findall(r"^### (.+?)\s*$", reference, re.M)
        self.assertEqual(headings, expected)
        design_principles = self.md_subsection(doc, "design-principles")
        self.assertRegex(design_principles, r"(?i)no declared external prerequisites")
        self.assertIn("documented principles", design_principles)
        self.assertIn("evidence-based tradeoffs", design_principles)
        self.assertNotRegex(design_principles, r"(?i)priority ladder|invariants")
        empirical = self.md_subsection(doc, "empirical-research")
        self.assertIn("`design-principles`", empirical)
        self.assertIn("`project-goals`", empirical)
        self.assertIn("documented principles", empirical)
        self.assertIn("evidence-based tradeoffs", empirical)
        self.assertNotRegex(empirical, r"(?i)invariants and priority ladder")
        self.assertIn("Installed repository skills", empirical)
        self.assertIn("primary web sources", empirical)
        project_goals = self.md_subsection(doc, "project-goals")
        self.assertRegex(project_goals, r"(?i)required: none")

        section = self.md_subsection(doc, "wt-github-pr")
        self.assertIn("`git`", section)
        self.assertIn("`gh`", section)
        self.assertIn("`wt-commit`", section)

    def test_wt_github_pr_dependency_doc_shared_binaries_and_counts_parity(self) -> None:
        doc = self.dependency_doc()
        expected = self.skill_inventory_order()
        self.assertEqual(len(expected), 14)
        configured = {name: state for name, state in self.local_config_skills() if name in expected}
        self.assertEqual(sum(state == "installed" for state in configured.values()), 10)
        self.assertEqual(sum(state == "uninstalled" for state in configured.values()), 4)
        self.assertEqual(set(expected) - configured.keys(), set())

        shared = self.md_subsection(doc, "Shared binaries")
        git_row = next((line for line in shared.splitlines() if line.startswith("| `git` |")), None)
        self.assertIsNotNone(git_row, "missing git shared-binaries row")
        self.assertIn("`wt-github-pr`", git_row.split("|")[2])
        gh_row = next((line for line in shared.splitlines() if line.startswith("| `gh` |")), None)
        self.assertIsNotNone(gh_row, "missing gh shared-binaries row")
        self.assertEqual(
            gh_row,
            "| `gh` | `wt-github-pr` | syncing the head branch and creating the PR |",
        )

        for statement in (
            "prerequisites of the 14 local skills",
            "`ls skills/` yields 14 skill directories plus `lib/`",
            "| `./` (this repository, `provider.type: local`) | the 14 local skills |",
            "ten of the 14 local skills have `state: installed`",
            "14 headings and 14 matrix rows against `ls skills/`",
            "All 14 local skill directories are listed in this config block with their",
        ):
            self.assertIn(statement, doc)

        gaps = self.md_section(doc, "4. Known gaps")
        self.assertNotIn("Directories not listed in the local config", gaps)
        for skill in ("design-principles", "empirical-research", "project-goals"):
            self.assertNotIn(f"`{skill}`", gaps)
        config_states = dict(self.local_config_skills())
        explicit_uninstalled = sorted(name for name, state in config_states.items() if state == "uninstalled" and name in expected)
        unconfigured = sorted(set(expected) - set(config_states))
        state_row = next(line for line in doc.splitlines() if line.startswith("| Local skill itself `uninstalled` |"))
        for name in explicit_uninstalled:
            self.assertIn(name, state_row)
        self.assertEqual(unconfigured, [])
        self.assertIn("explicitly uninstalled", state_row)
        self.assertIn("every local skill directory has an entry", state_row)

        self.assertNotRegex(doc, r"(?i)\beleven\b|\bthirteen\b")
        self.assertNotRegex(doc, r"\b(?:11|13) (?:local skills|skill directories|headings|matrix rows)\b")

    def test_wt_github_pr_dependency_doc_stamp_is_current(self) -> None:
        doc = self.dependency_doc()
        match = re.search(
            r"^Verified against base commit `([0-9a-f]{7,})` on (\d{4}-\d{2}-\d{2}) \(UTC\) — inventory reproduced with `ls skills/`\.$",
            doc,
            re.M,
        )
        self.assertIsNotNone(match, "missing or malformed verification stamp line")
        stamp_commit, stamp_date = match.groups()
        self.assertEqual(stamp_commit, "e87cbe38605e8bebd03e4a45b413301940d1e35d")
        datetime.date.fromisoformat(stamp_date)
        self.assertEqual(stamp_date, "2026-12-30")


if __name__ == "__main__":
    unittest.main()
