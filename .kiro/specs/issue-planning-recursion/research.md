# Research: issue-planning-recursion

## Scope

Light discovery for the existing planning workflow and its vendored host-runtime adapters. No new library is proposed. The repository lacks the Kiro design and research templates and core steering documents; the skill permits an inline structure in that case.

## Findings

- `skills/kp-issue-plan/SKILL.md` performs launch before its launched-agent revalidation section. An explicit entry decision is needed before launch.
- The Herdr TUI adapter has caller pane information and host workspace information, but the exact reliable identity contract needs validation. Git branch and worktree identity alone do not identify the calling host session.
- Desktop detection checks for available binaries and a server. `hc ls` can show terminals and their working directories, but the inspected adapter has no means to bind the caller to a particular terminal. A live Desktop server therefore does not establish the caller's session.
- The canonical `skills/lib/host-runtime.sh` defines `hr_diagnostic`; the three bundled adapters invoke it without defining it. Their differences must be reconciled without discarding skill-specific behavior.
- TUI `agent-start` can return `strategy: reuse` for an idle Pi agent without delivering the provided launch arguments. Its `agent-prompt` operation derives a name from the issue rather than using the returned pane identifier; the existing contract does not prove that this identifies the reused agent.
- `hr_git_worktree_path` needs verification against the requested repository before its result can authorize a current-context decision.
- The planning skill requires an issue-key directory name, while the adapter permits a configured Worktrunk path template. Design must preserve the gate or specify an approved change explicitly.

## Synthesis

The common problem is trustworthy entry routing; the shared host adapter is the existing boundary for runtime-specific evidence. Reuse the existing adapter rather than adding a separate host layer. Do not infer Desktop caller identity from terminal cwd or the existence of a Desktop server. Diagnostic handling should reuse the canonical bounded and redacted policy, preserving existing adapter-specific operations.

## Design Review Blocker

The approved requirements require a launched agent to continue when its session is verified, and require a stop when a matching worktree's session cannot be verified. The currently inspected Desktop adapter has no proven caller-to-terminal identity or validated launch-context propagation contract. A concrete, testable Desktop identity mechanism or an explicit operator-assisted resolution must be established before a design can satisfy these requirements without guessing. The TUI reuse target and delivery confirmation similarly need a verified host contract before specifying a safe handoff.
