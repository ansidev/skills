---
name: kp-issue-plan
description: Use this skill when planning a Kanpal backlog issue before implementation. It creates an isolated issue worktree, launches a planning agent, guides kiro-discovery and the approved requirements/design/tasks workflow, then moves the issue to todo only after the specification is complete and approved.
license: MIT
---
# kp-issue-plan compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue plan` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/plan.md`) and forward every token supplied
after `/kp-issue-plan` unchanged, in the same order, as the inputs to
`/kp-issue plan`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
