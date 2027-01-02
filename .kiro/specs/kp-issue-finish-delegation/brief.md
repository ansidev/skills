# Brief: kp-issue-finish-delegation

## Problem
Agents running `kp-issue finish` can falsely stop when the workflow delegates to `wt-rebase`: they may report that no distinct skill invocation tool is available even when the skill instructions are loaded and executable. This interrupts an authorized closeout before rebase and merge, and reports an unverified blocker.

## Current State
The canonical finish workflow instructs agents to invoke `wt-rebase` through an agent-specific skill mechanism and to stop if it cannot complete. The repository has contract coverage for the documented invocation forms, but it does not explicitly require checking whether the loaded skill procedure can be followed when a separate invocation tool is absent. The adjacent `kp-issue-agent-portability` spec covers invocation conventions and shell prohibition, not this false-stop behavior.

## Desired Outcome
A finish run follows the supported execution path for the loaded `wt-rebase` workflow when available. If the rebase truly cannot be performed, the report names the confirmed unavailable capability and identifies independent authorized steps that remain possible, without claiming an untried path is unavailable.

## Approach
Clarify the delegation and blocker-resolution contract in the existing finish workflow, and extend its focused contract checks to cover both executable loaded instructions and genuinely unavailable operation paths. Keep the change within the canonical workflow and its repository contract tests.

## Scope
- **In**: Finish-to-`wt-rebase` delegation instructions; distinguishing absent invocation tooling from inability to execute the loaded procedure; accurate blocker reporting; focused contract checks.
- **Out**: Changes to `wt-rebase` rebase semantics, host-runtime behavior, Kanpal APIs, issue lifecycle policy, and general skill invocation conventions already covered by the adjacent portability spec.

## Boundary Candidates
- The nested-skill delegation and fallback contract in `skills/kp-issue/commands/finish.md`.
- Contract checks that verify executable loaded instructions are followed and actual blockers are reported precisely.

## Out of Boundary
- Rewriting `wt-rebase` itself or changing Git rebase commands and conflict handling.
- Adding a platform-specific skill invocation tool or changing agent integrations.
- Changing finish workflow merge, cleanup, or issue-status safety rules.

## Upstream / Downstream
- **Upstream**: The `kp-issue finish` workflow, the `wt-rebase` skill procedure, and the active agent's supported skill-loading mechanism.
- **Downstream**: Operators completing issue closeout and maintainers relying on finish workflow contract checks.

## Existing Spec Touchpoints
- **Extends**: None.
- **Adjacent**: `kp-issue-agent-portability` covers invocation conventions and shell prohibition; this spec adds the false-stop and precise-blocker behavior. Existing finish safety constraints remain authoritative.

## Constraints
Preserve finish workflow safety rules: never bypass required rebase handling, never claim an unavailable capability without checking the supported path, and keep the issue status unchanged when a genuine blocker prevents completion. Keep all specification files in the ASK-68 linked worktree.
