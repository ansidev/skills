---
name: kp-issue-new
description: Use this skill whenever the user wants to create a new issue in Kanpal. This includes requests to "file a bug", "create a issue", "log an issue", or any mention of tracking a new task or bug in Kanpal.
license: MIT
---
# kp-issue-new compatibility entry point

This skill is a compatibility entry point only. It contains no workflow
instructions of its own.

Redirect: invoke the canonical `/kp-issue new` workflow in the `kp-issue`
skill (`skills/kp-issue/commands/new.md`) and forward every token supplied
after `/kp-issue-new` unchanged, in the same order, as the inputs to
`/kp-issue new`.

If the `kp-issue` skill or its command file cannot be loaded, report that and
stop. Do not reconstruct the workflow from this file.
