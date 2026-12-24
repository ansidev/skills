---
name: kp-issue
description: Use this skill as the single entrypoint for the kp-issue skill family, invoked as `/kp-issue <command> <inputs>` with a command of new, plan, start, finish, or rename. It parses the first token as the command, forwards the remaining tokens unchanged as inputs, and routes to the matching kp-issue-<command> workflow; a missing or unknown command reports the supported command list and stops before any action.
license: MIT
---

# kp-issue

## When to use

Use this skill whenever the user invokes the kp-issue family through one entrypoint, for example `/kp-issue new "add feature"` or `/kp-issue plan ASK-33`, instead of calling a `kp-issue-<command>` skill directly. This skill is a thin dispatcher only: each command's workflow stays in its existing `kp-issue-<command>` skill, which remains the single canonical instruction set.

## Arguments

Invocation: `/kp-issue <command> <inputs>`

- The first positional token after `/kp-issue` is `<command>`.
- Every remaining token after `<command>` is `<inputs>` for that command. Preserve those tokens unchanged: same order, same values, no rewriting, no added defaults, and no dropped tokens.

## Rejection: missing or unknown command

Supported commands are exactly `new`, `plan`, `start`, `finish`, and `rename`. A command is valid only when `<command>` exactly equals one of those tokens.

If the first positional token is missing, or it is not one of the supported commands, report the supported command list and stop:

```text
Supported commands: new, plan, start, finish, rename
Usage: /kp-issue <command> <inputs>
```

A missing or unknown command is a stop condition. Report the list above and end the invocation immediately, BEFORE reading any file, loading any workflow or `SKILL.md`, invoking any Kanpal, git, or host operation, or taking any other action or side effect. Never guess or suggest a closest command, and never continue as though a command were selected.

## Routing

Proceed only when `<command>` matched exactly one supported command. Each command maps to exactly one canonical instruction set:

| `<command>` | Canonical instruction set |
| ----------- | ------------------------- |
| `new`       | `<skill-directory>/../kp-issue-new/SKILL.md` |
| `plan`      | `<skill-directory>/../kp-issue-plan/SKILL.md` |
| `start`     | `<skill-directory>/../kp-issue-start/SKILL.md` |
| `finish`    | `<skill-directory>/../kp-issue-finish/SKILL.md` |
| `rename`    | `<skill-directory>/../kp-issue-rename/SKILL.md` |

1. Resolve the mapped path `<skill-directory>/../kp-issue-<command>/SKILL.md`, where `<skill-directory>` is the absolute directory of this `kp-issue` skill (the directory containing this `SKILL.md`).
2. Load and follow that file completely as the canonical instruction set for this invocation. There is no programmatic skill loader; read the file and apply its instructions directly, without substituting a summary, paraphrase, or guess.
3. Bind `<skill-directory>` inside that loaded workflow to the sibling skill's directory, `<skill-directory>/../kp-issue-<command>` (the directory containing the loaded `SKILL.md`), so every `<skill-directory>` path reference in that workflow resolves against its own skill directory.
4. Pass the remaining tokens after `<command>` unchanged as that workflow's positional inputs. Do not reorder, rewrite, drop, or inject tokens.
5. End dispatch here: the loaded workflow owns all further steps, including its own argument parsing, pre-flight checks, stop conditions, actions, and final report.
