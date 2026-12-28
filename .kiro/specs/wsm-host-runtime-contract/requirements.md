# Requirements Document

## Introduction
Define the wsm-backed contract for the host-runtime adapter so that `docs/host-runtime.md` specifies, without ambiguity, how every current host-runtime operation maps onto the `wsm` CLI: which wsm command and capability backs it, how the wsm tool is selected from existing runtime detection, how identifiers translate between wsm and the adapter's current model, and what contract applies to operations wsm cannot perform. This spec produces contract documentation only; it does not change runtime behavior.

## Boundary Context
- **In scope**: The documented contract for detect, worktree-create/lookup/rename/remove, workspace-lookup/get/rename/close, planning-context, agent-start, and agent-prompt under wsm-backed runtimes; tool selection; identifier mapping; capabilities matrix; error-code contract; the transitional agent-operations bridge; git-worktree responsibility boundary.
- **Out of scope**: Implementing the wsm-backed adapter in `host-runtime.sh` or vendored copies; changing runtime detection behavior; adding wsm agent launch/send support upstream; changes to consuming skills' workflows.
- **Adjacent expectations**: `wsm` v0.0.0 command surface and per-tool capabilities are external inputs that may evolve; git/worktrunk remain responsible for worktree lifecycle; existing adapter envelope (`ok`/`runtime`/`op`/`data|error`) and error-code semantics must be preserved by anything implementing this contract.

## Requirements

### Requirement 1: Complete operation mapping
**Objective:** As a maintainer implementing the wsm-backed adapter, I want every current host-runtime operation mapped explicitly, so that no operation's wsm backing is left ambiguous.

#### Acceptance Criteria
1. The contract shall state, for each of `detect`, `worktree-create`, `worktree-lookup`, `worktree-rename`, `worktree-remove`, `workspace-lookup`, `workspace-get`, `workspace-rename`, `workspace-close`, `planning-context`, `agent-start`, and `agent-prompt`, exactly one of: the wsm command and capability that backs it, a typed refusal code, or a documented gap with rationale.
2. When an operation has no wsm equivalent, the contract shall name the typed error or bridge path that applies instead of leaving the operation unmapped.
3. The contract shall mark which mapped operations depend on capabilities that differ between wsm tools (for example `agent_status` present for `herdr` but absent for `tern`).

### Requirement 2: Runtime detection and tool selection
**Objective:** As an adapter implementer, I want deterministic rules for choosing the wsm tool, so that a detected runtime never invokes another host's commands.

#### Acceptance Criteria
1. When runtime detection yields `herdr-tui` or `herdr-desktop`, the contract shall specify the corresponding `wsm --tool` value.
2. When runtime detection yields `tern`, the contract shall specify the corresponding `wsm --tool` value.
3. If runtime detection yields `unknown` or fails, the contract shall preserve the existing `unknown`/`DETECT_FAILED` outcomes and shall not select a wsm tool by fallback.
4. The contract shall state that tool selection derives only from the detected runtime (or explicit configuration), never from probing another host's state.

### Requirement 3: Normalized identifier model
**Objective:** As an adapter implementer, I want a single documented identifier translation model, so that callers keep using stable IDs while wsm uses its own references.

#### Acceptance Criteria
1. The contract shall define how adapter workspace IDs, terminal addresses, and issue-key-derived names correspond to wsm `ref`/`native_id` values for spaces, tabs, and panes.
2. When an operation accepts an identifier, the contract shall state which form the caller supplies and which form is sent to wsm.
3. The contract shall document the naming convention for issue-keyed spaces/tabs/panes so that `worktree-*` operations resolve consistently.

### Requirement 4: Capabilities matrix
**Objective:** As a maintainer, I want a per-tool capabilities matrix, so that capability-gated behavior is documented rather than discovered at runtime.

#### Acceptance Criteria
1. The contract shall list the observed wsm capabilities for each supported tool (`herdr`, `tern`) as of wsm v0.0.0.
2. When a required capability is absent for the selected tool, the contract shall define the resulting typed outcome.
3. The contract shall note that capabilities are version-sensitive and name the wsm version the matrix was observed against.

### Requirement 5: Agent operations contract
**Objective:** As a kp-issue workflow author, I want an explicit contract for agent launch and prompt, so that current herdr/tern functionality is preserved while wsm lacks those commands.

#### Acceptance Criteria
1. The contract shall define `agent-start` and `agent-prompt` as wsm-backed only when wsm exposes a launch/send capability; until then they shall be served by a documented adapter-owned host bridge invoking the same host's native commands.
2. The contract shall mark the agent-op bridge as transitional with the condition that removes it (wsm gaining agent launch/send support).
3. If neither wsm nor the host bridge can perform an agent operation for a detected runtime, the contract shall specify the typed refusal returned.
4. The contract shall prohibit the agent-op bridge from invoking a different host's commands than the detected runtime's own.

### Requirement 6: Error-code contract
**Objective:** As an adapter implementer, I want wsm failures mapped to the existing typed error model, so that callers handle errors uniformly across runtimes.

#### Acceptance Criteria
1. When a wsm command fails or returns malformed output, the contract shall map the failure to an existing adapter error code or define a new typed code with its trigger condition.
2. The contract shall preserve existing codes including `unknown`, `DETECT_FAILED`, `RUNTIME_UNSUPPORTED`, and workspace/worktree not-found codes, stating which apply to wsm-backed paths.
3. The contract shall state whether wsm stderr/diagnostic output is subject to the same redaction and truncation rules as current host-command diagnostics.

### Requirement 7: Boundary preservation
**Objective:** As a repository maintainer, I want the contract to keep non-wsm responsibilities explicit, so that the documentation does not silently expand scope.

#### Acceptance Criteria
1. The contract shall state that git worktree create/remove/rename remain responsibilities of git/worktrunk and are not delegated to wsm.
2. The contract shall state that this specification requires no runtime behavior change; implementation is a separate issue.
3. When documenting "adding a new host runtime," the contract shall describe the wsm-backed path (register tool, map capabilities, define identifiers) alongside any still-required native bridge.

### Requirement 8: Contract completeness for implementation
**Objective:** As the future implementer, I want the document sufficient to implement the wsm-backed adapter without re-deriving design decisions.

#### Acceptance Criteria
1. The contract shall include at least one worked example per operation family showing the exact wsm invocation shape (command, target form, JSON expectations) for a wsm-backed runtime.
2. The contract shall enumerate every current adapter operation and confirm each appears in the mapping of Requirement 1.
3. The contract shall identify any operation whose wsm backing is partial (for example create supported but get unsupported) and specify the composite behavior.
