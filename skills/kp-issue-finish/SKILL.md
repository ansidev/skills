---
description: Use this skill to finish a kanpal issue after the user has manually reviewed and approved the implementation. When the user asks to finish, close out, land, or wrap up a kanpal issue, this skill will be activated.
license: MIT
metadata:
    local-path: /Users/ansidev/projects/personal/agent-skills/skills/skills/kp-issue-finish
name: kp-issue-finish
---
# kp-issue-finish compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue finish` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/finish.md`) and forward every token supplied
after `/kp-issue-finish` unchanged, in the same order, as the inputs to
`/kp-issue finish`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
