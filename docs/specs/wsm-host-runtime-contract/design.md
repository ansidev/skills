# Design Document

## Overview
This spec rewrites `docs/host-runtime.md` into the complete wsm-backed host-runtime adapter contract. The document gains: a fixed operation-disposition vocabulary, a full operation→wsm mapping table for all 12 adapter ops across runtime families, runtime→`--tool` selection rules, a normalized identifier model, a per-tool capabilities matrix pinned to wsm v0.0.0, an error-code contract including one new code (`WSM_FAILED`), and the transitional agent-operations bridge. No runtime code changes; the deliverable is documentation sufficient for a follow-up implementation issue to rewrite `host-runtime.sh` without re-deriving decisions.

**Users**: Maintainers implementing or reviewing the wsm-backed adapter; authors of kp-issue skills that consume the adapter.
**Impact**: Changes the contract-of-record for host-runtime from "herdr/hc/hc-tern direct commands" to "wsm-normalized commands + bounded native bridge", while preserving the JSON envelope, detection semantics, and safety invariants callers rely on.

### Goals
- Every current adapter op has exactly one documented disposition: `wsm:<command>`, `bridge:<path>`, `refuse:<code>`, or `n/a` (runtime-internal).
- Tool selection, identifier translation, capabilities, and error mapping are specified precisely enough to implement without design decisions.
- Agent ops keep working via a same-host transitional bridge with an explicit removal condition.

### Non-Goals
- Changing `skills/lib/host-runtime.sh` or vendored copies.
- Adding wsm agent launch/send support (upstream wsm work).
- Changing runtime detection logic or the JSON envelope shape.
- Migrating git worktree lifecycle to wsm (stays on git/worktrunk).

## Boundary Commitments

### This Spec Owns
- The content of `docs/host-runtime.md`: operation mapping, tool selection, identifier model, capabilities matrix, error codes, agent-bridge contract, and the "adding a new host runtime" checklist.
- The `WSM_FAILED` error code definition and its trigger conditions.
- The transitional status and removal condition of the agent-operations bridge.

### Out of Boundary
- `skills/lib/host-runtime.sh`, `skills/kp-issue/lib/host-runtime.sh`, and all runtime behavior.
- The `wsm` tool itself and its per-host capabilities.
- Consuming skills' invocation syntax or workflows.
- `docs/skill-dependencies.md` content (it already delegates contract authority to `docs/host-runtime.md`; no edit needed unless wording conflicts — flagged as a verification step, not owned scope).

### Allowed Dependencies
- wsm v0.0.0 observed command surface (external; version-pinned in the doc).
- Existing adapter envelope `{ok, runtime, op, data|error}` and existing error codes.
- git/worktrunk for worktree lifecycle.
- Host-native agent commands (`herdr`, `hc`, tern equivalents) solely inside the documented bridge.

### Revalidation Triggers
- wsm releases a version changing command shapes, target syntax, or capabilities → re-verify mapping tables and capabilities matrix.
- wsm adds agent launch/send capability → remove bridge dispositions for `agent-start`/`agent-prompt`.
- Adapter gains new ops or runtime families → extend mapping table.
- `ref`/`native_id` format changes per tool → revisit identifier model.

## Architecture

### Existing Architecture Analysis
The adapter is a single bash dispatcher (`hr_*` functions behind one `case` on `op`) emitting a JSON envelope. Runtime families today: `herdr-tui`, `herdr-desktop`, `tern`, `outside`, `unknown`. The contract doc already sections: runtime detection, envelope, operations/command mappings, capabilities matrix, error codes, safety invariants, "adding a new host runtime". The wsm contract extends these sections rather than replacing the document structure.

### Contract Structure (target `docs/host-runtime.md` layout)

```mermaid
graph TB
    Doc[docs/host-runtime.md] --> Det[Runtime detection and tool selection]
    Doc --> Map[Operation disposition mapping]
    Doc --> Ids[Identifier model]
    Doc --> Caps[Capabilities matrix]
    Doc --> Err[Error code contract]
    Doc --> Bridge[Agent operations bridge]
    Doc --> Ext[New host runtime checklist]
    Map --> Wsm[wsm commands]
    Map --> Git[git worktrunk worktree ops]
    Map --> BridgeOps[bridge agent ops]
```

- Selected pattern: extend-in-place contract document (see research.md decision table).
- The mapping table is the centerpiece: rows = the 12 dispatch ops, columns = runtime family (`herdr-tui`/`herdr-desktop` share `wsm --tool herdr`; `tern` → `--tool tern`; `outside`/`unknown` unchanged).

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Documentation | Markdown | Contract of record | Single file, `docs/host-runtime.md` |
| External CLI | wsm v0.0.0 | Normalized workspace ops | Version-pinned; capabilities differ per tool |
| External CLI | git / worktrunk (`wt`) | Worktree lifecycle | Unchanged responsibility |

## File Structure Plan

### Modified Files
- `docs/host-runtime.md` — major revision: add wsm tool-selection rules, operation disposition mapping table, identifier model, capabilities matrix, `WSM_FAILED` error contract, agent-bridge section, updated new-runtime checklist. Existing envelope/detection/safety sections are preserved and cross-referenced, not duplicated.

No new files. No runtime files touched.

## System Flows

One non-trivial flow deserves a diagram: how an adapter op resolves under the new contract.

```mermaid
flowchart TD
    Op[Adapter op invoked] --> Det{runtime detected?}
    Det -->|unknown or failed| Refuse1[unknown or DETECT_FAILED]
    Det -->|herdr family| Tool1[wsm tool herdr]
    Det -->|tern| Tool2[wsm tool tern]
    Det -->|outside| Native1[outside native path unchanged]
    Tool1 --> Lookup{op disposition}
    Tool2 --> Lookup
    Lookup -->|wsm command| RunWsm[wsm JSON call]
    Lookup -->|bridge| RunBridge[same-host native command]
    Lookup -->|refuse| Refuse2[typed error code]
    Lookup -->|n/a| Internal[adapter-internal handling]
    RunWsm --> Env[JSON envelope response]
    RunBridge --> Env
    Refuse2 --> Env
```

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1 | Complete operation mapping | Mapping table section | Disposition vocabulary `wsm:`/`bridge:`/`refuse:`/`n/a` | Op resolution flow |
| 2 | Runtime detection and tool selection | Tool-selection rules | runtime→`--tool` table | Op resolution flow |
| 3 | Normalized identifier model | Identifier model section | caller form vs wsm `ref`/`native_id` | — |
| 4 | Capabilities matrix | Capabilities matrix section | per-tool capability lists @ wsm v0.0.0 | — |
| 5 | Agent operations contract | Agent-bridge section | `bridge:` dispositions + removal condition | Op resolution flow |
| 6 | Error-code contract | Error-code section | `WSM_FAILED` + existing codes | — |
| 7 | Boundary preservation | Boundary Commitments + git/worktree rows | git/worktrunk ownership statement | — |
| 8 | Implementation-ready contract | Whole document; worked examples per op family | wsm invocation shapes | Op resolution flow |

## Components and Interfaces

### Contract Document (`docs/host-runtime.md`)

| Field | Detail |
|-------|--------|
| Intent | Single source of truth mapping adapter ops to wsm commands/capabilities, bridges, and refusals |
| Requirements | 1, 2, 3, 4, 5, 6, 7, 8 |
| Owner / Reviewers | Repo maintainer |

**Responsibilities & Constraints**
- Defines the disposition vocabulary: `wsm:<command>`, `bridge:<host-native path>` (TRANSITIONAL), `refuse:<ERROR_CODE>`, `n/a`.
- Mapping table covers all 12 dispatch ops: `detect`, `worktree-create`, `worktree-lookup`, `worktree-rename`, `worktree-remove`, `workspace-lookup`, `workspace-get`, `workspace-rename`, `workspace-close`, `planning-context`, `agent-start`, `agent-prompt`.
- Preserves existing sections (envelope, detection, safety invariants); wsm content integrates without duplicating them.

**Dependencies**
- Inbound: implementing issue (future), `docs/skill-dependencies.md` (references it as contract source) (P0)
- Outbound: wsm v0.0.0 CLI surface (P0), git/worktrunk (P1), host-native agent binaries inside bridge only (P1)
- External: none beyond listed CLIs

**Contracts**: State [x] (the document IS the contract; no Service/API/Event contracts apply)

##### State Management (document-as-contract)
- State model: normative statements + tables; dispositions are the state machine for op resolution.
- Consistency: single file; cross-references by section anchor, no duplicated normative text.
- Versioning: wsm observations pinned to v0.0.0 with revalidation triggers listed in Boundary Commitments.

**Implementation Notes**
- Integration: rewrite in place; keep heading hierarchy compatible with existing links from `docs/skill-dependencies.md` and skill files.
- Validation: every op in the dispatch `case` (host-runtime.sh ~line 1286) must appear exactly once in the mapping table — mechanically checkable.
- Risks: tern pane-id format unverified (open question below); doc size growth mitigated by table-driven format.

### Operation Disposition Table (content contract)

The design fixes these dispositions; the document must express them:

| Op | herdr (`--tool herdr`) | tern (`--tool tern`) | Notes |
|----|------------------------|----------------------|-------|
| `detect` | n/a — env/probe detection unchanged | n/a | wsm is not a detection oracle |
| `worktree-create` | git/worktrunk for repo; `wsm new space <ISSUE-KEY> --dir <path>` for host workspace | same | workspace creation becomes wsm-backed |
| `worktree-lookup` | git/worktrunk + `wsm list` match by dir/name | same | composite |
| `worktree-rename` | git/worktrunk rename; `wsm rename space:<id>` if space exists | same | order: git first, then wsm |
| `worktree-remove` | git/worktrunk remove; `wsm close space:<id>` for host workspace | same | close after git removal |
| `workspace-lookup` | `wsm list --json` + filter | same | returns `native_id` as `workspace_id` |
| `workspace-get` | `wsm list --json` + filter (no dedicated get) | same | composite; document as such |
| `workspace-rename` | `wsm rename space:<native_id> <name>` | same | |
| `workspace-close` | `wsm close space:<native_id>` (`--force` policy documented) | same | |
| `planning-context` | `wsm list` for workspace+pane state; pane busy via `surface.status`/`agent_status` capability | `agent_status` absent → typed partial result or `refuse:` per doc decision | capability-gated fidelity |
| `agent-start` | `bridge:` herdr native launch (TRANSITIONAL) | `bridge:` tern native launch (TRANSITIONAL) | removal: wsm agent capability |
| `agent-prompt` | `bridge:` herdr/hc native send (TRANSITIONAL) | `bridge:` tern native send (TRANSITIONAL) | same removal condition |

### Tool Selection Rules (content contract)

| Detected runtime | wsm invocation |
|------------------|----------------|
| `herdr-tui`, `herdr-desktop` | `wsm --tool herdr …` |
| `tern` | `wsm --tool tern …` |
| `unknown` / detection failure | no wsm call; existing `unknown`/`DETECT_FAILED` |
| `outside` | no wsm call; existing outside path |

Selection derives only from detection output or explicit adapter configuration; never from probing other hosts.

### Identifier Model (content contract)

- wsm `ref` = `{host, namespace, native_id}`; the adapter exposes `native_id` as the caller-facing ID (`workspace_id`, pane/terminal address).
- Target-taking ops accept `<kind>:<native_id>` (`space:`, `tab:`, `pane:`); lookup/get ops accept bare `native_id` or name.
- Created spaces/tabs/panes use the issue key as the name (`<ISSUE-KEY>` convention preserved).
- `--host`/`--namespace` are fixed by adapter configuration, not per-call caller input (allowed dependency; documented).

### Capabilities Matrix (content contract)

Pinned to wsm v0.0.0, sourced from `wsm capabilities --json`:

| Capability | herdr | tern |
|------------|-------|------|
| agent_status | yes | no |
| close | yes | yes |
| create_space | yes | yes |
| create_tab | yes | yes |
| floating_panes | no | yes |
| focus | yes | yes |
| namespaces | yes | no |
| rename | yes | yes |
| split | yes | yes |
| subscribe | yes | yes |

Absent required capability → `refuse:RUNTIME_UNSUPPORTED` (existing code). Version-sensitivity note mandatory.

### Error Code Contract (content contract)

| Condition | Code |
|-----------|------|
| wsm non-zero exit, malformed JSON, missing expected fields | `WSM_FAILED` (new) |
| Required capability absent for selected tool | `RUNTIME_UNSUPPORTED` (existing) |
| Workspace/tab/pane not found in `wsm list` output | existing not-found codes |
| Runtime `unknown` / detection failure | `unknown` / `DETECT_FAILED` (existing, unchanged) |
| wsm stderr/diagnostics | same `hr_diagnostic` redaction + 512-char truncation as host commands |

## Error Handling

### Error Strategy
wsm failures collapse to `WSM_FAILED` with redacted diagnostics; semantic absences (capability, not-found) keep their typed codes so callers can branch without parsing wsm output.

### Error Categories and Responses
- **Caller errors**: invalid identifier form → existing argument-error path.
- **Host/tool errors**: wsm CLI failure → `WSM_FAILED`; missing capability → `RUNTIME_UNSUPPORTED`.
- **Bridge errors**: unchanged from current host-native handling.

## Testing Strategy

Docs-only spec; verification is document review, not runtime tests.

| Test item | What it verifies | Why it matters |
|-----------|------------------|----------------|
| Op coverage check | All 12 dispatch ops appear exactly once in mapping table | Requirement 1/8 completeness; mechanically checkable against host-runtime.sh dispatch |
| Disposition vocabulary check | Every mapping cell uses only `wsm:`/`bridge:`/`refuse:`/`n/a` | Prevents ambiguous prose dispositions |
| Cross-reference check | `docs/skill-dependencies.md` and skill files' references to `docs/host-runtime.md` still resolve | Contract remains the single source |
| Version pin check | Capabilities matrix names wsm v0.0.0 | Revalidation trigger is explicit |

## Open Questions / Risks

- **tern pane `native_id` format**: observed only for herdr (`wMR:p1`-style). Implementation issue must probe `wsm list --tool tern --json` before locking identifier examples; doc marks tern-specific examples as provisional.
- **`wsm close --force` policy**: whether adapter passes `--force` for `workspace-close`/`worktree-remove` is a safety-invariant decision the document must state explicitly (default proposal: never `--force` unless current host command already did).
- **`wsm split --dir` naming collision**: flag means split direction, not directory — document calls this out to prevent implementer error.
