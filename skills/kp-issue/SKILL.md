---
name: kp-issue
description: Use this skill as the single entrypoint for the kp-issue skill family, invoked as `/kp-issue <command> <inputs>` with a command of new, plan, start, finish, or rename. It parses the first token as the command, forwards the remaining tokens unchanged as inputs, and routes to the matching internal command file under `commands/`; a missing or unknown command reports the supported command list and stops before any action.
license: MIT
---

# kp-issue

## Invocation

Load this skill through each agent's skill mechanism; skill names are never executed as shell commands. Use the invocation form supported by the agent:

- Codex: `$kp-issue <command> <inputs>`
- OpenCode: `@kp-issue <command> <inputs>`
- Common: `/kp-issue <command> <inputs>`
- Pi/omp: `/skill:kp-issue <command> <inputs>`

## When to use

Use this skill whenever the user invokes the kp-issue family through one entrypoint, for example `/kp-issue new "add feature"` or `/kp-issue plan ASK-33`, instead of calling a `kp-issue-<command>` skill directly. This skill is a thin dispatcher only: each command's workflow lives in its own file under `commands/` inside this skill.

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

A missing or unknown command is a stop condition. Report the list above and end the invocation immediately, BEFORE reading any file, loading any workflow or command file, invoking any Kanpal, git, or host operation, or taking any other action or side effect. Never guess or suggest a closest command, and never continue as though a command were selected.

## Routing

Proceed only when `<command>` matched exactly one supported command. Each command maps to exactly one internal instruction file:

| `<command>` | Instruction file |
| ----------- | ---------------- |
| `new`       | `<skill-directory>/commands/new.md` |
| `plan`      | `<skill-directory>/commands/plan.md` |
| `start`     | `<skill-directory>/commands/start.md` |
| `finish`    | `<skill-directory>/commands/finish.md` |
| `rename`    | `<skill-directory>/commands/rename.md` |

1. Resolve the mapped path `<skill-directory>/commands/<command>.md`, where `<skill-directory>` is the absolute directory of this `kp-issue` skill (the directory containing this `SKILL.md`).
2. Load and follow that file completely as the instruction set for this invocation. There is no programmatic skill loader; read the file and apply its instructions directly, without substituting a summary, paraphrase, or guess.
3. Keep `<skill-directory>` bound to this `kp-issue` skill's directory (the directory containing this `SKILL.md`) and `<skill-directory>/lib` and `<skill-directory>/scripts` as this skill's bundled adapter and scripts, so every `<skill-directory>` path reference in that workflow resolves inside this skill.
4. Pass the remaining tokens after `<command>` unchanged as that workflow's positional inputs. Do not reorder, rewrite, drop, or inject tokens.
5. End dispatch here: the loaded workflow owns all further steps, including its own argument parsing, pre-flight checks, stop conditions, actions, and final report.
