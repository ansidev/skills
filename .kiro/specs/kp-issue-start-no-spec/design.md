# Technical Design

## Overview

This feature adds an opt-in direct implementation mode to the existing `kp-issue start` workflow. Issue implementers can invoke `/kp-issue start <issue-key> --no-spec` (with the flag and issue key in either order) to route an issue that does not need a Kiro spec through `/goal` with explicit TDD, verification, and evidence instructions.

The default invocation retains the approved-spec gate and `/kiro-impl` handoff. Both modes continue through the existing issue, assignment, worktree, and runtime preconditions and existing implementation completion lifecycle.

### Goals
- Preserve the spec-backed default behavior and its stop conditions.
- Add a predictable, opt-in `/goal` handoff without a Kiro spec.
- Make provider requirements and measurable completion evidence explicit.

### Non-Goals
- Implement or install `/goal` providers or Superpowers skills.
- Change issue status, assignment, worktree, or runtime policies.
- Change `kp-issue plan`, `kp-issue finish`, or the shared dispatcher contract.

## Boundary Commitments

### This Spec Owns
- Parsing the start workflow's issue key and optional `--no-spec` flag.
- Selecting the existing spec-backed handoff or the direct `/goal` handoff after shared preconditions.
- The `/goal` instruction contract and user-facing dependency and completion guidance.
- Repository documentation and contract checks for these behaviors.

### Out of Boundary
- The internal implementation behavior of `/goal` providers.
- Installation and availability management for external provider extensions or skills.
- Issue lifecycle changes outside the existing start workflow.

### Allowed Dependencies
- The shared `kp-issue` dispatcher, which forwards remaining tokens unchanged.
- Existing Kanpal, host-runtime, issue-worktree, and assignment gates in `start.md`.
- `/kiro-impl` for default mode.
- A compatible `/goal` provider for direct mode; `tmonk/pi-goal-x` is documented for Pi and oh-my-pi.
- `obra/superpowers` TDD and verification skills when available; the direct instructions remain explicit regardless of their availability.

### Revalidation Triggers
- A change to dispatcher token forwarding or `start` argument conventions.
- A change to shared start preconditions or completion lifecycle.
- A provider change that alters `/goal` invocation or evidence behavior.
- A change to the repository dependency-guide format or named Superpowers skills.

## Architecture

### Existing Architecture Analysis

The shared skill dispatcher routes `start` to `skills/kp-issue/commands/start.md` and preserves the input tokens. The start workflow owns issue retrieval, assignment, worktree and runtime gates, spec approval, implementation handoff, validation, commit, and `in-review` transition. This feature inserts mode selection into that workflow and keeps both implementation branches behind the existing shared preconditions.

### Architecture Pattern & Boundary Map

**Selected pattern**: Extend the existing command workflow with a small opt-in branch. No new runtime component or abstraction is needed.

```mermaid
flowchart TD
    Input[Start arguments] --> Parse[Parse one issue key and optional flag]
    Parse --> Shared[Existing issue assignment worktree and runtime gates]
    Shared --> Mode{No spec flag}
    Mode -->|No| Spec[Verify all three spec approvals]
    Spec -->|Approved| Impl[Invoke kiro impl]
    Mode -->|Yes| Provider[Require goal provider]
    Provider -->|Available| Goal[Invoke goal with TDD and evidence instructions]
    Spec -->|Blocked| Stop[Report blocker and stop]
    Provider -->|Unavailable| Stop
    Impl --> Complete[Existing validation commit and in review lifecycle]
    Goal --> Complete
```

The mode branch occurs after shared preconditions. Only direct mode bypasses the Kiro spec approval check; it does not bypass other start gates. The existing completion lifecycle remains authoritative in both modes, with direct-mode reporting including measured evidence and verification results.

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Workflow | Markdown skill instructions | Describe parsing, gates, handoffs, and reporting | Existing convention; no runtime dependency added |
| Contract checks | Python `unittest` | Protect start and dispatcher behavior | Extend existing `tests/test_issue_skills.py` cases |
| External agent skills | Superpowers TDD and verification skills | Support direct-mode implementation where available | Guidance only; instructions do not assume automatic loading |
| Direct handoff provider | `/goal` extension/plugin | Execute direct implementation goal | Pi/oh-my-pi guidance names `tmonk/pi-goal-x`; other agents need a compatible provider |

## File Structure Plan

### Modified Files
- `skills/kp-issue/commands/start.md` — document flag parsing, retain shared and default gates, add direct `/goal` instructions and completion report requirements.
- `tests/test_issue_skills.py` — cover either-order argument selection, unchanged default approval gate, direct provider/TDD/evidence guidance, and both handoff outcomes.
- `docs/skill-dependencies.md` — add or update conditional `/goal` and Superpowers dependency guidance using the existing matrix and per-skill conventions.
- `docs/skills/kp-issue/workflow.md` — document the optional direct branch and preserve the existing lifecycle summary.

## System Flows

The flow above captures the branch point and shared gate ordering. Invalid or missing issue input follows the existing start behavior; a missing direct-mode provider stops before implementation.

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | Parse one key and optional flag in either order | Start workflow | Start arguments | Parse |
| 1.2 | Keep no-flag mode as default | Start workflow | Start arguments | Parse |
| 1.3 | Preserve missing-key behavior | Start workflow | Existing user prompt | Parse |
| 2.1 | Require three approvals by default | Start workflow | Spec metadata | Spec |
| 2.2 | Stop with specific spec blocker | Start workflow | User-facing report | Spec blocked |
| 2.3 | Preserve existing default lifecycle gates | Start workflow | Kanpal and host-runtime gates | Shared, Complete |
| 3.1 | Skip only spec requirements in direct mode | Start workflow | Mode selection | Shared, Goal |
| 3.2 | Invoke `/goal` first with TDD, verification, and evidence instructions | Start workflow | `/goal` handoff | Goal |
| 3.3 | Stop if provider is unavailable | Start workflow | Provider prerequisite | Provider blocked |
| 3.4 | Preserve validation, commit, and `in-review` completion lifecycle | Start workflow | Existing completion contract | Complete |
| 3.5 | Report result, evidence, and verification | Start workflow | Completion report | Complete |
| 4.1 | Name optional Superpowers skills | Start workflow and dependency guide | Dependency guidance | Goal |
| 4.2 | Document per-agent `/goal` provider requirement | Start workflow and dependency guide | Provider guidance | Provider |
| 4.3 | Avoid unsupported loading and portability claims | Start workflow and dependency guide | Dependency guidance | Goal |
| 5.1 | Report performed verification and result | Start workflow | Completion report | Complete |
| 5.2 | Point to measurable reviewable evidence | Start workflow | Evidence reference | Complete |
| 5.3 | Report failure without claiming successful verification | Start workflow | Completion report | Complete |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies | Contracts |
|-----------|--------------|--------|--------------|------------------|-----------|
| Start workflow | Issue lifecycle | Parse mode, enforce shared gates, and dispatch to one implementation path | 1.1–5.3 | Kanpal, host-runtime, `/kiro-impl` or `/goal` | Workflow contract |
| Issue skill contract checks | Validation | Protect argument, gate, handoff, and documentation behavior | 1.1–5.3 | Start workflow and repository docs | Test contract |

### Start Workflow

- **Intent**: Own all command arguments and the decision between the two implementation handoffs.
- **Requirements**: 1.1–5.3.
- **Dependencies**: Existing Kanpal and host-runtime preconditions (P0); `/kiro-impl` for default mode (P0 after spec approval); compatible `/goal` provider for direct mode (P0 for that mode); Superpowers skills where available (P1 guidance).
- **Contract**: Accept exactly one issue key and optional `--no-spec` in either order. After shared preconditions, no flag requires unambiguous requirements/design/tasks approvals and then `/kiro-impl`. The flag skips only that spec gate, requires a `/goal` provider, and invokes `/goal` with explicit TDD, verification, and measurable evidence instructions. Provider absence stops before implementation.
- **Implementation Notes**: Keep one source of truth in `start.md`; retain existing lifecycle operations. Direct completion reports the verification result, measured evidence, and evidence location. Do not imply provider portability or automatic skill loading.

### Issue Skill Contract Checks

- **Intent**: Verify the start mode contract and its documentation.
- **Requirements**: 1.1–5.3.
- **Dependencies**: `start.md` and the dependency/workflow docs.
- **Contract**: Focused cases assert both argument orders, default approval checks, direct handoff instructions, provider failure guidance, and evidence reporting without changing shared dispatcher routing.
- **Implementation Notes**: Extend `tests/test_issue_skills.py`; keep runtime behavior checks for assignment, worktree, and runtime gates intact.

## Error Handling

- Missing issue key: preserve the current prompt for the key.
- Missing or ambiguous spec, or an unapproved phase in default mode: stop and report the specific condition before `/kiro-impl`.
- Missing `/goal` provider in direct mode: stop before implementation and identify the required provider capability.
- Failed implementation or verification: report the observed failure and do not claim successful verification.

## Testing Strategy

- **Contract tests**: Verify issue key and flag parsing in both orders, default spec approval enforcement, and direct mode's no-spec handoff.
- **Dependency and documentation checks**: Verify skill names, Pi/oh-my-pi provider guidance, compatible-provider requirement for other agents, and no unsupported portability or automatic-loading claims.
- **Lifecycle regression checks**: Preserve existing assignment, worktree/runtime, dispatcher routing, validation, commit, and `in-review` contract assertions.
- **Evidence reporting checks**: Verify direct-mode completion guidance includes verification outcome, measured evidence, and a reviewable evidence reference.
