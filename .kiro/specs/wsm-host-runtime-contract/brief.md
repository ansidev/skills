# Brief: wsm-host-runtime-contract

## Problem
`skills/lib/host-runtime.sh` and its vendored copies call host binaries (`herdr`, `herdr-app`, `hc`) directly for every operation. Each new terminal host requires bespoke adapter code, and callers cannot reason about capability differences between hosts (e.g. `herdr` exposes `agent_status`, `tern` does not). The `wsm` CLI already normalizes workspace operations across `herdr` and `tern`, but the adapter contract does not define how host-runtime maps onto it.

## Current State
- `docs/host-runtime.md` documents the JSON envelope, runtime detection, per-operation command mappings, capabilities matrix, error codes, and safety invariants for the current herdr/tern/hc-based adapter.
- `host-runtime.sh` (~1366 lines) implements ops: `detect`, `worktree-create/lookup/rename/remove`, `workspace-lookup/get/rename/close`, `planning-context`, `agent-start`, `agent-prompt` — with separate `_tui`/`_desktop`/`_tern`/`_outside` code paths per runtime.
- `wsm` v0.0.0 provides `list`, `new space|tab`, `focus`, `rename`, `close`, `split`, `capabilities`, `namespaces`, `tool` with `--tool herdr|tern`, `--json`, `--host`, `--namespace` flags.
- Observed wsm capabilities: `herdr` = agent_status, close, create_space, create_tab, focus, namespaces, rename, split, subscribe; `tern` = close, create_space, create_tab, floating_panes, focus, rename, split, subscribe (no agent_status, no namespaces).
- wsm has NO agent launch/prompt command — `agent-start`/`agent-prompt` cannot be wsm-backed today.

## Desired Outcome
`docs/host-runtime.md` (and any contract artifacts it references) fully specifies the wsm-backed adapter: every current host-runtime operation mapped to a wsm command/capability, a typed refusal, or a documented gap; tool selection derived from existing runtime detection; a normalized identifier model (wsm `ref`/`native_id` vs workspace IDs and terminal addresses); and an explicit decision for agent operations — implemented as an adapter-owned transitional bridge so current herdr/tern launch/prompt keeps working until wsm grows those commands.

## Approach
Documentation/contract spec only — no runtime behavior changes. Extend `docs/host-runtime.md` with: (1) an operation-to-wsm mapping table covering all adapter ops; (2) a capabilities matrix per wsm tool; (3) tool-selection rules mapping detected runtime → `wsm --tool`; (4) identifier translation rules (workspace ID ↔ wsm space ref/native_id, terminal address ↔ pane ref); (5) the agent-op bridge contract marked transitional; (6) error-code mapping from wsm failures to existing typed errors (`RUNTIME_UNSUPPORTED`, `DETECT_FAILED`, etc.); (7) updated "adding a new host runtime" checklist for wsm-backed tools.

## Scope
- **In**: operation→wsm mapping; capabilities matrix; tool selection from runtime detection; identifier model; error-code contract; agent-op bridge contract; docs/host-runtime.md rewrite/extension; contract test updates if the repo's tests pin doc behavior.
- **Out**: implementing the wsm-backed adapter in `host-runtime.sh`; changing runtime detection behavior; changing Kanpal APIs; git worktree lifecycle (stays on git/worktrunk); adding wsm agent launch support (upstream wsm work).

## Boundary Candidates
- Operation mapping + capabilities matrix (per-op wsm command or typed refusal).
- Tool selection + identifier translation model.
- Agent-op transitional bridge contract.
- Error-code and safety-invariant updates for wsm failures.

## Out of Boundary
- Any change to `skills/lib/host-runtime.sh` or vendored copies' behavior.
- Implementing wsm agent-start/agent-prompt (wsm lacks the commands).
- Specs for other skills that consume the adapter.

## Upstream / Downstream
- **Upstream**: `wsm` CLI v0.0.0 command surface and per-tool capabilities (external, may evolve).
- **Downstream**: a future implementation issue that rewrites `host-runtime.sh` against this contract; all kp-issue skills consuming the adapter.

## Existing Spec Touchpoints
- **Adjacent**: `kp-issue-agent-portability` (completed; explicitly excluded host-runtime behavior changes), `issue-planning-recursion` (uses the adapter), `skill-dependencies` (documents host-runtime prerequisite).
- **Extends**: none — this is a new contract spec.

## Constraints
- Preserve the adapter's JSON envelope (`{ok, runtime, op, data|error}`) and `unknown`/`DETECT_FAILED` semantics.
- Never fall back to another host's commands for a detected runtime.
- wsm v0.0.0 is the observed surface; contract must note version sensitivity.
- Git worktree create/remove/rename stays on git/worktrunk unless wsm explicitly covers it (it does not today).
