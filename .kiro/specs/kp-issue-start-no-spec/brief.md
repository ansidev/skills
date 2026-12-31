# Brief: kp-issue-start-no-spec

## Problem
Issue implementers need to start work on directly implementable changes that do not warrant a Kiro specification. The current `kp-issue start` workflow requires an approved specification for every issue, blocking those tasks or encouraging an informal bypass.

## Current State
`start` verifies an approved requirements, design, and tasks specification before it invokes `/kiro-impl`. The adjacent `kp-issue-agent-portability` spec explicitly excludes new command behavior and issue lifecycle changes, so this capability needs its own spec.

## Desired Outcome
`/kp-issue start <issue-key>` keeps its current approved-spec gate by default. An explicit `--no-spec` argument selects a direct implementation path that first invokes `/goal` with instructions to use test-driven development, verify the completed implementation, and record measurable evidence users can review.

## Approach
Add a strictly opt-in `--no-spec` branch to the existing start workflow. Keep the default spec-backed flow intact. In the direct path, require a `/goal` provider: document `tmonk/pi-goal-x` for Pi and oh-my-pi; other coding agents need a compatible extension or plugin that provides `/goal`. State TDD and verification requirements directly in the goal instructions because `/goal` does not establish automatic loading of the named Superpowers skills.

## Scope
- **In**: Argument parsing, branch selection and sequencing, preserving the default approval gate, `/goal` instructions, dependency guidance, and completion reporting with reviewable measurable evidence.
- **Out**: Changes to `/goal` implementations, installation or provisioning of external skills/plugins, changes to `kp-issue plan` or `kp-issue finish`, and weakening or bypassing the default approved-spec gate.

## Boundary Candidates
- Start argument parsing and mode selection.
- Spec-backed handoff versus direct `/goal` handoff.
- Dependency and completion-evidence guidance.

## Out of Boundary
- Implementing or maintaining `/goal` providers.
- Automatically installing Superpowers skills or agent extensions.
- Changing issue state transitions or implementation execution beyond choosing the correct handoff.

## Upstream / Downstream
- **Upstream**: Kanpal issue lookup and existing start worktree/assignment gates; installed agent skill mechanisms; `/goal` provider in direct mode.
- **Downstream**: `/kiro-impl` for the default spec-backed path; `/goal` for the explicit direct path; users reviewing completion evidence.

## Existing Spec Touchpoints
- **Extends**: None. `kp-issue-agent-portability` explicitly excludes new command behavior.
- **Adjacent**: `kp-issue-agent-portability` for agent invocation and skill dependency guidance; existing `start` command workflow and its contract tests.

## Constraints
`--no-spec` is opt-in and must not weaken default behavior. The direct path must not imply that `/goal` automatically loads `obra/superpowers` skills or that `tmonk/pi-goal-x` supports agents beyond Pi/oh-my-pi. Dependency use is conditional on availability; `/goal` instructions must still state the TDD and verification obligations. No license incompatibility was found for the cited MIT-licensed projects.
