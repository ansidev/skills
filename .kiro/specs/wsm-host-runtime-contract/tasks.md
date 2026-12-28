# Implementation Plan

## Task Format Template

- [ ] {{NUMBER}}. {{TASK_DESCRIPTION}}
  - {{DETAIL_ITEM_1}}
  - {{OBSERVABLE_COMPLETION_ITEM}}
  - _Requirements: {{REQUIREMENT_IDS}}_

## Tasks

- [x] 1. Document runtime detection and wsm tool selection
  - Extend the runtime detection section of `docs/host-runtime.md` with the runtime→`wsm --tool` mapping: `herdr-tui`/`herdr-desktop` → `herdr`, `tern` → `tern`, `outside`/`unknown` → no wsm call.
  - State explicitly that selection derives only from detection output or adapter configuration, never from probing another host, and that `unknown`/`DETECT_FAILED` semantics are unchanged.
  - Observable completion: a reader can determine the exact `wsm --tool` value for every detected runtime without ambiguity.
  - _Requirements: 2_

- [x] 2. Document the normalized identifier model
  - Add an identifier-model section defining caller-facing IDs as wsm `native_id` values, the `<kind>:<native_id>` target syntax for `space:`/`tab:`/`pane:`, and the `<ISSUE-KEY>` naming convention for created spaces/tabs/panes.
  - State that `ref.host`/`ref.namespace` are fixed by adapter configuration (`--host`/`--namespace`), not per-call caller input.
  - Flag tern pane `native_id` format as provisional pending an implementation-time probe of `wsm list --tool tern --json`.
  - Observable completion: each identifier-accepting operation has a documented input form and wsm-facing form.
  - _Requirements: 3_

- [x] 3. Document the per-tool capabilities matrix
  - Add a capabilities matrix pinned to wsm v0.0.0 listing `agent_status`, `close`, `create_space`, `create_tab`, `floating_panes`, `focus`, `namespaces`, `rename`, `split`, `subscribe` for `herdr` and `tern`.
  - State that absent required capabilities produce `RUNTIME_UNSUPPORTED` and that the matrix is version-sensitive.
  - Observable completion: every capability difference between the two tools is visible in one table with its typed outcome.
  - _Requirements: 4_

- [x] 4. Write the operation disposition mapping table
  - Add the mapping table covering all 12 dispatch ops (`detect`, `worktree-create`, `worktree-lookup`, `worktree-rename`, `worktree-remove`, `workspace-lookup`, `workspace-get`, `workspace-rename`, `workspace-close`, `planning-context`, `agent-start`, `agent-prompt`) for herdr and tern runtime families.
  - Use only the fixed dispositions `wsm:<command>`, `bridge:<path>`, `refuse:<code>`, `n/a`; include composite ops (`workspace-get` = `wsm list` + filter; worktree ops = git/worktrunk + wsm workspace step) explicitly.
  - Include at least one worked wsm invocation example per operation family showing command, target form, and JSON expectations.
  - Observable completion: every op in the `host-runtime.sh` dispatch case appears exactly once with a valid disposition.
  - _Requirements: 1, 8_

- [x] 5. Document the agent-operations bridge contract
  - Add the agent-operations section defining `agent-start`/`agent-prompt` as `bridge:` dispositions invoking the detected host's own native commands, marked TRANSITIONAL.
  - State the removal condition (wsm exposing an agent launch/send capability), the prohibition on cross-host invocation, and the typed refusal when neither wsm nor the bridge can serve the runtime.
  - Observable completion: a reader can state when the bridge exists, what it may call, and what removes it.
  - _Requirements: 5_

- [x] 6. Document the error-code contract
  - Extend the error-code section with `WSM_FAILED` (wsm non-zero exit, malformed JSON, missing fields), its redacted/truncated diagnostic rules matching `hr_diagnostic`, and the mapping of capability absence → `RUNTIME_UNSUPPORTED`, not-found → existing codes, detection failure → `unknown`/`DETECT_FAILED`.
  - Observable completion: every wsm failure mode named in the design maps to exactly one typed code.
  - _Requirements: 6_

- [x] 7. Preserve boundaries and update the new-runtime checklist
  - State that git worktree create/remove/rename remain git/worktrunk responsibilities and that this spec requires no runtime behavior change.
  - Rewrite the "adding a new host runtime" checklist for the wsm-backed path (register tool, map capabilities, define identifiers) alongside any still-required native bridge; call out the `wsm split --dir` direction-not-directory naming collision.
  - Observable completion: the checklist produces a complete wsm-backed adapter definition for a hypothetical third tool.
  - _Requirements: 7, 8_

- [x] 8. Validate contract completeness against the adapter
  - Cross-check `docs/host-runtime.md` against the `host-runtime.sh` dispatch case: confirm all 12 ops are mapped, all dispositions use the fixed vocabulary, all error codes referenced exist in the error section, and references from `docs/skill-dependencies.md` still resolve.
  - Observable completion: a verification note (in the doc or commit message) records the op-coverage check passing with zero unmapped ops.
  - _Requirements: 1, 8_
