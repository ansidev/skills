---
name: kp-issue-rename
description: Use this skill to rename a kanpal issue key from an old key to a new key, updating the git branch, worktree, host workspace, specification folder, and tracked references. When the user asks to rename an issue key, change an issue identifier, or move an issue from one key to another, this skill will be activated.
license: MIT
---
# kp-issue-rename compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue rename` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/rename.md`) and forward every token supplied
after `/kp-issue-rename` unchanged, in the same order, as the inputs to
`/kp-issue rename`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
