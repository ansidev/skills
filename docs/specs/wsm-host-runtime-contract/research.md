# Research & Design Decisions

---
**Purpose**: Capture discovery findings, architectural investigations, and rationale that inform the technical design.

## Summary
- **Feature**: `wsm-host-runtime-contract`
- **Discovery Scope**: Simple Addition (documentation/contract spec; no runtime code changes)
- **Key Findings**:
  - `wsm` v0.0.0 exposes `list`, `new space|tab`, `focus`, `rename`, `close`, `split`, `capabilities`, `tool`, `version` with global `--tool`, `--host`, `--namespace`, `--json`, `--config` flags; registered tools are `herdr` and `tern`.
  - Capabilities differ per tool: `herdr` adds `agent_status` and `namespaces`; `tern` adds `floating_panes`; neither has an agent launch/send capability.
  - `wsm list --json` returns spaces with `ref:{host,namespace,native_id}`, `name`, and nested `tabs[]` each carrying pane layout with per-pane `ref` and `surface.status` — enough to back `workspace-lookup`/`get` and partially `planning-context`.
  - No tests or hooks pin `docs/host-runtime.md` content; `docs/skill-dependencies.md` already designates it as the single contract source, so the change stays inside one document.

## Research Log

### wsm command surface (v0.0.0, probed 2026-12-28)
- **Context**: The contract must name exact wsm commands; issue description listed them but shapes were unverified.
- **Sources Consulted**: `wsm --help`, per-subcommand `--help`, `wsm capabilities --tool herdr|tern --json`, `wsm tool list --json`, live `wsm list --tool herdr --json`.
- **Findings**:
  - `wsm list` — no positional args; JSON array of spaces.
  - `wsm new space <name> [--dir <path>]` — creates a space; `--dir` sets working directory (maps to worktree path).
  - `wsm new tab <space-id> [--dir <path>]` — creates a tab inside a space.
  - `wsm focus <space|tab|pane>:<native-id>`; `wsm rename <space|tab>:<native-id> <name>`; `wsm close <space|tab|pane>:<native-id> [--force]`; `wsm split <pane-id> [--dir row|column]` (note: `--dir` here means split direction, not directory — naming collision worth documenting).
  - Target syntax is `<kind>:<native-id>` where `native_id` already embeds scope (e.g. `wMR`, `wMR:t1`, `wMR:p1`).
  - `wsm list --json` space objects: `ref`, `name`, `tabs[]`; tab objects: `ref`, `title`, `order`, `layout.split|pane` tree; pane objects carry `cwd` and `surface.{kind,name,status}`.
- **Implications**: `workspace-get` has no dedicated wsm command — it is a `list` + filter composite. `planning-context`'s pane-busy diagnostic can read `surface.status`/`agent_status` capability where present; `tern` lacks `agent_status`, so busy-state fidelity differs per tool and must be documented as a capability-gated gap.

### Adapter operation inventory
- **Context**: Requirement 1 demands an explicit disposition for every current op.
- **Sources Consulted**: `skills/lib/host-runtime.sh` (dispatch at ~line 1286), `docs/host-runtime.md`.
- **Findings**: Dispatch ops are `detect`, `agent-start`, `agent-prompt`, `worktree-create`, `worktree-lookup`, `worktree-rename`, `worktree-remove`, `workspace-lookup`, `planning-context`, `workspace-close`, `workspace-get`, `workspace-rename`. Runtime families: `herdr-tui`, `herdr-desktop`, `tern`, `outside`, `unknown`. Agent ops today shell out to `herdr`/`hc` (tui) and host-native equivalents (desktop/tern).
- **Implications**: Mapping table must cover 12 ops × runtime families; `detect` itself stays env/probe-based (wsm is not a detection oracle).

### Consumers of the contract doc
- **Context**: File Structure Plan must list only files that actually change.
- **Sources Consulted**: `grep` over `tests/`, `hooks/`, `config.yaml`, `docs/skill-dependency.md`.
- **Findings**: No test asserts on `docs/host-runtime.md`; `docs/skill-dependencies.md:29` already names it the single contract source. Vendored copies (`skills/lib/host-runtime.sh`, `skills/kp-issue/lib/host-runtime.sh`) are runtime code — out of scope.
- **Implications**: File Structure Plan = modify `docs/host-runtime.md` only.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Single contract doc | Extend `docs/host-runtime.md` in place with wsm sections | Matches issue AC verbatim; one source of truth already referenced by skill-dependencies | Document grows (~220 → ~450 lines) | Selected |
| Split wsm contract into new file | `docs/host-runtime-wsm.md` referenced from main doc | Smaller files | Violates "docs/host-runtime.md contains the mapping" AC; adds a second contract source | Rejected |
| JSON/YAML machine-readable contract | Structured mapping file consumed by adapter later | Parseable | Premature — no consumer exists; issue asks for documentation sufficient for implementation | Rejected (YAGNI) |

## Design Decisions

### Decision: Operation disposition vocabulary
- **Context**: Requirement 1 needs exactly one disposition per op.
- **Alternatives**: free prose per op vs. fixed vocabulary.
- **Selected Approach**: Three-valued disposition per op per runtime family — `wsm:<command>` (with required capability), `bridge:<host-native path>` (transitional), `refuse:<ERROR_CODE>` — plus `n/a` where the op is runtime-agnostic (git-backed or detection-internal).
- **Rationale**: Fixed vocabulary makes the mapping table mechanically checkable and prevents ambiguous "partially supported" states.
- **Trade-offs**: Slightly more rigid than prose; acceptable for a contract.
- **Follow-up**: Implementation issue must honor the same vocabulary when writing dispatch code.

### Decision: Agent operations = transitional adapter-owned bridge
- **Context**: wsm v0.0.0 has no launch/send capability; approved direction at discovery.
- **Alternatives**: typed `RUNTIME_UNSUPPORTED` (rejected at discovery — drops working functionality); capability-gated hybrid fallback (rejected — dual paths blur the contract).
- **Selected Approach**: `agent-start`/`agent-prompt` keep calling the detected host's native commands (`herdr`/`hc` for herdr runtimes, tern equivalents for tern) through the adapter, documented as `bridge:` dispositions marked TRANSITIONAL. Removal condition: wsm exposes an agent launch/send capability in `capabilities` output.
- **Rationale**: Preserves working behavior (correctness first) while every wsm-covered op is normalized; bridge is same-host only, so the no-cross-host-fallback invariant holds.
- **Trade-offs**: Contract retains host-specific agent paths until upstream wsm grows; explicitly bounded by the removal condition.
- **Follow-up**: Implementation issue adds a capability probe so the bridge auto-disables when wsm gains agent ops.

### Decision: New error code `WSM_FAILED`
- **Context**: Requirement 6.1 requires mapping wsm command failures; existing codes (`WORKSPACE_LIST_FAILED` etc.) are host-command-specific.
- **Alternatives**: reuse host-specific codes (misleading provenance); per-op wsm codes (explosion).
- **Selected Approach**: One new typed code `WSM_FAILED` for wsm CLI non-zero exit, malformed JSON, or missing expected fields; capability absence maps to existing `RUNTIME_UNSUPPORTED`; not-found maps to existing workspace/worktree not-found codes.
- **Rationale**: Single provenance-marked code keeps caller handling uniform without proliferating codes.
- **Trade-offs**: Callers must learn one new code; documented in error-code section.
- **Follow-up**: None — contract-level decision.

### Decision: Identifier model — expose `native_id`, accept `<kind>:<native_id>`
- **Context**: Requirement 3 needs caller-facing vs wsm-facing forms.
- **Alternatives**: expose full `ref` object; expose bare native_id.
- **Selected Approach**: Adapter continues to return `workspace_id`/`terminal address` strings equal to wsm `native_id` values (e.g. `wMS`, `wMS:p1`-style pane ids as emitted by the tool). Callers may pass either the bare id or the `<kind>:<native_id>` target form to ops that accept targets; the contract fixes which form each op accepts. Issue-key naming for created spaces/tabs stays `<ISSUE-KEY>` (existing convention), recorded in the doc.
- **Rationale**: Zero translation for callers; native_id is already scope-qualified by the tool.
- **Trade-offs**: `host`/`namespace` components of `ref` are not caller-visible; multi-host setups rely on `--host`/`--namespace` flags being fixed by configuration — documented as an allowed dependency.
- **Follow-up**: Implementation must verify pane native_id formats per tool (herdr `wMR:p1` observed; tern unverified — flagged as open question).

## Risks & Mitigations
- wsm v0.0.0 surface may change before implementation — Mitigation: contract pins observed version and marks capabilities version-sensitive; revalidation trigger recorded.
- `tern` pane-id format unverified — Mitigation: design flags it as an open question; implementation issue must probe `wsm list --tool tern` before finalizing identifier rules.
- Doc drift between contract and `host-runtime.sh` until implementation lands — Mitigation: spec explicitly states docs-only scope; implementation issue owns sync.

## References
- `wsm --help` / subcommand help output (v0.0.0, local install) — command surface
- `wsm capabilities --tool herdr|tern --json` — capability sets
- `wsm list --tool herdr --json` — JSON schema for spaces/tabs/panes
- `skills/lib/host-runtime.sh` — current dispatch ops and runtime families
- `docs/host-runtime.md` — existing contract structure being extended
- Kanban issue ASK-43 — scope and acceptance criteria
