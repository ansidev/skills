---
name: kp-issue-start
description: Use this skill to start working on the solution for the relevant kanpal issue. When the user asks to fix, correct, or start an issue in the kanpal, this skill will be activated.
license: MIT
---
# kp-issue-start compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue start` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/start.md`) and forward every token supplied
after `/kp-issue-start` unchanged, in the same order, as the inputs to
`/kp-issue start`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
