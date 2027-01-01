# Brief: kp-issue-omp-goal-launch

## Problem
An omp coding agent cannot launch implementation through the current `kp-issue start` direct handoff because it invokes the Pi `/goal` command. This blocks implementation for issues planned without a Kiro specification.

## Current State
`kp-issue start --no-spec` requires a compatible `/goal` provider. Its managed-host launch examples start Pi, and the host-runtime adapter identifies host UI integrations rather than the coding-agent runtime. The existing `kp-issue-agent-portability` specification explicitly excludes host-runtime behavior changes.

## Desired Outcome
When `kp-issue start` runs for the omp coding-agent runtime, it launches implementation with `omp --auto-approve --goal "<precise goal>"`. The goal includes the issue key, the approved specification or no-spec path, and the implementation scope needed to complete the issue in its isolated worktree. Existing launch behavior for other supported runtimes remains intact.

## Approach
Add an omp-specific launch path in the `kp-issue start` workflow, selected by an explicit, reliable omp runtime signal. Keep the existing launch behavior for other runtimes. The exact signal and how it is supplied by the omp session need to be established in the specification's design phase; do not infer omp from host-runtime identity or merely from the presence of an `omp` executable.

## Scope
- **In**: Runtime-specific implementation launch selection in `kp-issue start`; construction and quoting of the complete issue-specific omp goal; preserving existing launch behavior for other supported runtimes; contract coverage for both branches.
- **Out**: Changes to unrelated `kp-issue` commands, host worktree lifecycle behavior, and broader Kanpal issue lifecycle changes.

## Boundary Candidates
- Runtime identification at the `kp-issue start` handoff boundary.
- Building and invoking the omp goal command for the isolated issue worktree.
- Regression coverage for existing non-omp launch behavior.

## Out of Boundary
- Replacing the launch strategy for all runtimes.
- Adding or changing issue planning approval gates.
- Changing implementation scope beyond the selected issue and its accepted handoff mode.

## Upstream / Downstream
- **Upstream**: ASK-63 issue requirements; omp runtime's reliable agent-identity signal; the existing `kp-issue start` issue, worktree, and handoff checks.
- **Downstream**: Direct implementation agents launched for no-spec issues; existing Pi and other supported runtime launch paths.

## Existing Spec Touchpoints
- **Extends**: None. The existing `kp-issue-agent-portability` spec explicitly excludes host-runtime behavior changes.
- **Adjacent**: `kp-issue-agent-portability`, whose invocation and confirmation requirements should remain compatible without changing its boundary.

## Constraints
Use `omp --auto-approve --goal "<precise goal>"` for the omp runtime. Do not use the Pi `/goal` command on that path. Preserve appropriate launch behavior for other supported runtimes. Runtime selection must use a reliable explicit omp signal; host UI identity and executable availability alone are insufficient.
