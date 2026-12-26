# Brief: kp-issue-agent-portability

## Problem
People using `kp-issue` across Codex, OpenCode, Pi, omp, and other supported agents need the same workflows to explain the right invocation syntax and collect confirmations consistently. Today the skill metadata and command instructions do not clearly distinguish agent-specific invocation forms, confirmation questions are not governed by one portable shape, and the finish arguments omit short aliases for issue and base.

## Current State
- The top-level skill presents `/kp-issue` as the invocation without documenting Codex `$kp-issue`, OpenCode `@kp-issue`, or Pi/omp `/skill:kp-issue` conventions.
- `config.yaml` installs five legacy command skills (`kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`, and `kp-issue-rename`), and the dependency guide and contract tests require thin redirect files for them. Those five directories are absent from the current checkout.
- Command workflows refer to `ask_user_question` inconsistently and do not establish the required multiple-choice shape, ordering, recommendation description, and Other response.
- `finish.md` documents `--issue` and `--base` without the requested `-i` and `-b` aliases.
- `tests/test_issue_skills.py` has contract coverage for issue workflows and finish behavior, providing an existing place to guard these instructions.
- The completed `ask-39-finish-auto-approval` spec owns auto-approval behavior and is separate from this portability scope.

## Desired Outcome
All `kp-issue` entry and command guidance names each agent's invocation convention, configured legacy command names remain thin redirects to the common dispatcher, every confirmation uses the portable multiple-choice contract, `finish` accepts `-i` and `-b`, and repository checks pass with a deterministic no-marker host-detection test that expects the adapter's documented `unknown`/`DETECT_FAILED` outcome.

## Approach
Create one spec for the shared skill entrypoint, its five configured legacy compatibility redirects, command workflows, finish argument guidance, and contract tests. Keep command routing unchanged; restore only the existing thin redirects, clarify instructions, add aliases, and make the no-marker host-detection test independent of inherited host markers while checking the documented unknown-runtime error.

## Scope
- **In**: agent-specific invocation metadata and instructions; the five configured legacy command skill redirects; portable confirmation-question requirements at every confirmation step; `-i`/`-b` aliases for `finish`; contract checks and deterministic runtime-test setup.
- **Out**: changing host-runtime behavior, changing Kanpal APIs or workflow semantics, adding a new issue command, or implementing issue work outside the existing isolated-worktree flow.

## Boundary Candidates
- Skill metadata, the top-level `kp-issue` dispatcher, and the five configured legacy compatibility entrypoints.
- Command-specific confirmation steps across `new`, `plan`, `start`, `finish`, and `rename`.
- Finish argument parsing guidance and its `-i`/`-b` aliases.
- Contract checks for cross-agent invocation and confirmation consistency.

## Out of Boundary
- Host-runtime adapter implementation or behavior.
- Kanpal service changes and issue lifecycle policy.
- Runtime-specific agent launch or skill loading implementation.

## Upstream / Downstream
- **Upstream**: existing `kp-issue` skill metadata, command files, configured legacy skill names in `config.yaml`, adapter contract, dependency inventory, and `tests/test_issue_skills.py`.
- **Downstream**: users and agents invoking any `kp-issue` command, plus maintainers relying on skill contract tests.

## Existing Spec Touchpoints
- **Extends**: none.
- **Adjacent**: `ask-39-finish-auto-approval` defines finish auto-approval behavior; this spec preserves that behavior and addresses portability and aliases.

## Constraints
- Preserve command routing and existing workflow semantics except for the explicitly requested aliases and instruction clarifications.
- State invocation syntax per agent; do not imply `/kp-issue` works in every agent.
- Every confirmation instruction must direct agents to their `ask_user_question` tool, use a multiple-choice question, put the recommended option first with a description beginning `Recommended:`, and include Other.
- Keep every generated spec file inside the exact `ASK-42` linked worktree and use this repository's `docs/specs/` convention so `kp-issue start` can consume it.
