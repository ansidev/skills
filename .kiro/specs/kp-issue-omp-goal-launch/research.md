# Research & Design Decisions

## Summary
- **Feature**: `kp-issue-omp-goal-launch`
- **Discovery Scope**: Extension
- **Key Findings**:
  - The current `kp-issue start` direct path requires `/goal`; the managed-host launch examples start Pi.
  - `host-runtime` identifies host UI integrations, not coding-agent identity, so it cannot select OMP by itself.
  - `kanpal_get_me` returns the authenticated runtime configuration; the connected Pi record reports `runtime.type == "pi"`.
  - Kanpal's built-in runtime registry does not list OMP. The Agent Skills team has an OMP agent configured as `runtime.type == "custom"`, `runtime.name == "OMP"`, with a command ending in `omp`.
  - Local `omp --help` confirms `--goal` and `--auto-approve` options.

## Research Log

### Runtime identity and launch contract
- **Context**: ASK-63 requires an OMP-specific launch without changing other coding-agent launch behavior.
- **Sources Consulted**: `skills/kp-issue/commands/start.md`; `skills/kp-issue/lib/host-runtime.sh`; Kanpal `kanpal_get_me`, `kanpal_list_agent_runtimes`, and `kanpal_list_team_agents`; local `omp --help` output.
- **Findings**:
  - Host runtime values describe the host integration (Herdr TUI, Tern, or Herdr Desktop), not the coding agent.
  - The authenticated Kanpal agent record includes a nested runtime configuration; the current connected agent is a built-in Pi runtime.
  - Kanpal's built-in runtime registry does not include OMP. The team's OMP agent is configured as a custom runtime named exactly `OMP`, with an OMP command; this is the observed identity signal.
  - `kp-issue start` currently calls `kanpal_get_me` only when it needs to self-assign, so the OMP feature must make this identity lookup unconditional and run it before managed-host agent startup.
  - Built-in runtime types can be checked against `kanpal_list_agent_runtimes`; custom runtimes are identified by their configured name and command.
  - `omp --goal=<value>` starts a fresh interactive goal session and `--auto-approve` skips tool approval prompts.
  - Existing start behavior uses `/goal` for direct mode and `kiro-impl` for approved spec-backed mode.
- **Implications**: Select OMP only from the authenticated `custom` runtime record with exact name `OMP`; use the configured command only to launch it, not as the identity signal. Verify built-in types against Kanpal's registry and stop on missing, malformed, unregistered, or unverifiable identity. Keep existing handoff behavior for registered built-ins and complete non-OMP custom runtimes. For OMP, pass either the approved spec context or the no-spec issue objective into a fresh OMP goal.

### Existing tests and documentation
- **Context**: The feature must preserve other launch paths and remain covered by repository contracts.
- **Sources Consulted**: `tests/test_issue_skills.py`; `docs/skills/kp-issue/workflow.md`; `docs/skill-dependencies.md`; `.kiro/steering/tech.md`; `.kiro/steering/structure.md`.
- **Findings**:
  - `tests/test_issue_skills.py` has contract checks for the direct `/goal` handoff and managed host launch instructions.
  - The workflow diagram and dependency guide also describe `/goal` as the only direct-mode launch prerequisite.
  - The repository favors self-contained command workflows with Python contract tests and no new dependencies.
  - The current start workflow transitions a `todo` issue to `in-progress` before the implementation handoff; a launch failure therefore occurs after that transition.
  - Tern detection and worktree lookup succeed, but the host adapter returns `RUNTIME_UNSUPPORTED` for `agent-start`; a Pi session under Tern can continue inline after entering the exact issue worktree.
- **Implications**: Keep the implementation deliverables to the executable start workflow and its focused contract tests. The supplemental workflow diagram and dependency overview are adjacent documentation and are outside this issue's execution boundary. On an OMP launch failure, report failure without claiming implementation started and preserve the existing `in-progress` status rather than attempting a rollback.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Runtime-specific branch in `start` | Read current agent runtime configuration and use an OMP goal handoff only for the authenticated custom runtime named `OMP`. | Keeps the host adapter scoped to host operations; preserves known non-OMP paths. | Requires the Kanpal current-agent and built-in runtime registry contracts. | Selected; Kanpal currently configures OMP as a custom runtime. |
| Host-runtime adapter owns coding-agent selection | Extend the host adapter to choose and launch coding-agent binaries. | Centralizes managed launch. | Conflates host UI and coding-agent identity; expands adapter contract and TUI behavior beyond this issue. | Rejected; host identity is not agent identity. |
| Always launch OMP | Replace existing agent launch behavior with OMP. | One launch path. | Breaks existing behavior for Pi and other supported runtimes. | Rejected; conflicts with ASK-63 compatibility requirement. |

## Design Decisions

### Decision: Select OMP using the authenticated custom runtime identity
- **Context**: The host adapter reports host UI integration and cannot identify the coding agent.
- **Alternatives Considered**:
  1. Infer OMP from host UI identity or the presence of the `omp` executable.
  2. Read a dedicated OMP environment marker, which is not documented by the repository or the checked OMP references.
  3. Read the authenticated current-agent record from Kanpal.
- **Selected Approach**: Always call `kanpal_get_me` before assignment, status mutation, or managed-host startup. Select OMP only when the authenticated runtime has `type == "custom"`, exact `name == "OMP"`, and a configured command. Verify built-in runtime types against `kanpal_list_agent_runtimes`; accept non-OMP custom runtimes only with configured names and commands. Stop on unavailable, malformed, unregistered, or unverifiable identity.
- **Rationale**: The authenticated runtime configuration identifies the current Kanpal agent, while the observed OMP setup is a named custom runtime rather than a built-in `omp` type. The configured identity avoids confusing host UI or executable presence with the running coding agent.
- **Trade-offs**: Adds an unconditional current-agent lookup and a built-in runtime registry check before host launch. A changed Kanpal custom runtime name requires a matching update to the exact OMP identity check.
- **Follow-up**: Add contract tests for the custom OMP identity, registered non-OMP built-ins, and unknown or malformed identities.

### Decision: Keep OMP launch logic in the start workflow
- **Context**: OMP selects a coding-agent handoff; the existing host adapter owns host worktree and UI operations.
- **Alternatives Considered**:
  1. Add OMP agent-kind support to the shared host adapter.
  2. Branch in the start workflow after existing issue and worktree gates.
- **Selected Approach**: Keep runtime-specific implementation handoff in `start`; invoke `omp --auto-approve --goal` from the verified issue worktree for an OMP agent. Leave non-OMP handoffs unchanged.
- **Rationale**: This keeps the implementation change at the behavior owner and avoids adding a new host adapter contract.
- **Trade-offs**: The start workflow owns command construction and quoting for OMP; contract tests must cover the complete issue-specific goal and path selection.
- **Follow-up**: Preserve existing issue comment, status, worktree, validation, and commit gates around the new launch.

## Risks & Mitigations
- **The OMP agent configuration changes** — verify the authenticated custom runtime name and configured command; update the identity check only from that runtime metadata.
- **Goal omits part of the accepted scope** — test that issue key, mode, spec/task context when applicable, and isolated worktree are present.
- **Non-OMP behavior regresses** — retain and assert the existing `/goal`, `kiro-impl`, and managed-host launch behavior for other supported runtimes.

## References
- Local `omp --help` output — confirms the `--goal` and `--auto-approve` CLI options.
- `skills/kp-issue/commands/start.md` — current direct and spec-backed handoff behavior.
- `skills/kp-issue/lib/host-runtime.sh` — host detection and managed launch behavior.
- `tests/test_issue_skills.py` — repository contract-test patterns.
- Kanpal MCP `kanpal_get_me` contract — authenticated current-agent identity and runtime metadata.
