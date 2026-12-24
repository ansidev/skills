# Skill dependencies

This document states, for every local skill in `skills/`, what must already
exist before the skill can run. Use it before invoking a skill, not after a
step has already failed.

It is reachable in one hop from the two entry points a new reader opens first:
the "Skill dependencies" subsection of `README.md` (`## Manage skills`) and the
`docs/` bullet of `AGENTS.md` (`## Layout`).

Reading order:

1. [Summary matrix](#1-summary-matrix) — scan what every skill needs.
2. [Shared prerequisites](#2-shared-prerequisites) — set up the common pieces once.
3. [Per-skill reference](#3-per-skill-reference) — the concrete dependency list and the step that fails without it.
4. [Known gaps](#4-known-gaps) — where `config.yaml` does not satisfy a requirement.
5. [Troubleshooting](#5-troubleshooting) — match an observed failure to a recovery.

Each skill also has its own heading named exactly after its directory, so a
reader who wants one skill can jump straight to it.

## Scope

- In scope: prerequisites of the 16 local skills in `skills/`, as those skills
  themselves name them.
- Out of scope: the prerequisites of non-local skills declared in `config.yaml`
  (Superpowers, Kiro, Open Knowledge, Stitch, Orca, Worktrunk, and the rest),
  except where a local skill consumes one.
- `docs/host-runtime.md` stays the single source for the host-runtime contract.
  `config.yaml` stays the single source for install state. This document links
  to both and reports on the second.
- Nothing here asks you to modify a file under `skills/`.

## Legend

Dependency markers used in the matrix and in the per-skill sections, and
nowhere in any other form:

- `name (required)` — the skill stops or cannot complete its workflow without it.
- `name (optional)` — the skill runs without it, with a stated degradation or fallback.
- `— none` — the skill has no dependency in that category. It is written out so
  that "none" is distinguishable from "not investigated".
- `shared skills/kp-issue/lib/host-runtime (required)` — the skill calls, or
  ships for the skill family, the shared adapter at
  `skills/kp-issue/lib/host-runtime`.
  Sibling `kp-issue-*` skills resolve it at
  `<skill-directory>/../kp-issue/lib/host-runtime`, so the `kp-issue` skill must
  be co-installed alongside them.
- `described in prose (required)` — the skill depends on the host-runtime
  contract but does not call the shared adapter itself.

`name` is always the identifier the skill itself uses: the MCP tool name, the
sibling skill name, the CLI binary, or the environment variable.

Verified against base commit `9bd3259` on 2026-12-24 (UTC) — inventory reproduced with `ls skills/`.

`ls skills/` yields 16 skill directories, each a real skill with a matrix row
and a heading below. A skill named by a claim in this document but absent from
`skills/` would be published as `absent from skills/` and its claim marked
unverifiable; at this verification point no such skill exists.

## 1. Summary matrix

| Skill | MCP servers & tools | Sibling skills | CLI tools | Env vars | Host runtime |
|---|---|---|---|---|---|
| `ad-implement` | — none | `dispatching-parallel-agents` (required), `using-git-worktrees` (required), `test-driven-development` (required), `requesting-code-review` (required), `finishing-a-development-branch` (required) | — none | — none | — none |
| `ad-investigate` | — none | `superpowers:systematic-debugging` (required) | — none | — none | — none |
| `ad-research` | — none | `researcher` (required), `add-knowledge` (required) | — none | — none | — none |
| `ad-review-pr` | — none | `gh-axi` (optional) | `git` (required) | — none | — none |
| `add-knowledge` | `kb-okf` (required) | `open-knowledge` (required) | — none | — none | — none |
| `agent-read-session` | — none | — none | `find` (required), `python3` (required), `pi` (required), `opencode` (required) | — none | — none |
| `kp-issue` | `kanpal` (required), `ask_user_question` (required) | `kiro-discovery` (required), `kiro-spec-init` (required), `kiro-spec-requirements` (required), `kiro-spec-design` (required), `kiro-spec-tasks` (required), `kiro-impl` (required), `wt-rebase` (required), `add-knowledge` (required) | `bash` (required), `git` (required), `pi` (required), `python3` (required), `zoxide` (required) | — none | vendored lib/host-runtime (required) |
| `kp-issue` | — none | `kp-issue-new` (required), `kp-issue-plan` (required), `kp-issue-start` (required), `kp-issue-finish` (required), `kp-issue-rename` (required) | — none | — none | shared skills/kp-issue/lib/host-runtime (required) |
| `kp-issue-finish` | `kanpal` (required), `memory_add` (optional), `memory_search` (optional) | `wt-rebase` (required), `add-knowledge` (required) | `bash` (required), `git` (required), `wt` (optional) | — none | shared skills/kp-issue/lib/host-runtime (required) |
| `kp-issue-new` | `kanpal` (required), `ask_user_question` (required) | `kiro-spec-tasks` (required), `kp-issue-plan` (required), `kp-issue-start` (required) | — none | — none | described in prose (required) |
| `kp-issue-plan` | `kanpal` (required), `ask_user_question` (required) | `kiro-discovery` (required), `kiro-spec-init` (required), `kiro-spec-requirements` (required), `kiro-spec-design` (required), `kiro-spec-tasks` (required), `kp-issue-start` (required) | `bash` (required), `git` (required), `pi` (required), `zoxide` (required) | — none | shared skills/kp-issue/lib/host-runtime (required) |
| `kp-issue-rename` | `kanpal` (required) | — none | `bash` (required), `git` (required), `python3` (required) | — none | shared skills/kp-issue/lib/host-runtime (required) |
| `kp-issue-start` | `kanpal` (required) | `kiro-impl` (required) | `bash` (required), `git` (required), `pi` (required) | — none | shared skills/kp-issue/lib/host-runtime (required) |
| `kp-project-new` | `kanpal` (required), `ask_user_question` (required) | — none | — none | — none | — none |
| `wt-commit` | — none | — none | `git` (required) | — none | — none |
| `wt-github-pr` | — none | `wt-commit` (required) | `git` (required), `gh` (required) | — none | — none |
| `wt-rebase` | — none | — none | `git` (required) | — none | — none |

A dependency obtained only through another skill shows `— none` in its own row;
section 3 states the inheritance (for example `ad-research` reaching `kb-okf`
through `add-knowledge`).

## 2. Shared prerequisites

### The installer

Every `skill-manager-cli` command below requires the CLI itself. It is external
to this repository: install it first (the `README.md` `## Manage skills`
section assumes it is on `PATH`).

### Dependency repositories

These are the repositories declared in `config.yaml` that supply a local
skill's dependency. No other declared repository is needed by a local skill.

| Repository | Supplies | Local skills consuming it |
|---|---|---|
| `obra/superpowers` | `dispatching-parallel-agents`, `using-git-worktrees`, `test-driven-development`, `requesting-code-review`, `finishing-a-development-branch`, `systematic-debugging` | `ad-implement`, `ad-investigate` |
| `ansidev/kiro` | `kiro-discovery`, `kiro-spec-init`, `kiro-spec-requirements`, `kiro-spec-design`, `kiro-spec-tasks` | `kp-issue-new`, `kp-issue-plan` |
| `krzysztofdudek/ResearcherSkill` | `researcher` | `ad-research` |
| `kunchenguid/gh-axi` | `gh-axi` | `ad-review-pr` |
| `inkeep/open-knowledge-skills` | `open-knowledge` | `add-knowledge` |
| `./` (this repository, `provider.type: local`) | the 16 local skills | — |

In `config.yaml`, a `state:` value defaults to `installed`; `state: uninstalled`
removes that skill's managed links. Apply the whole configured state, or
install and remove one repository's skill:

```shellscript
skill-manager-cli apply
skill-manager-cli apply --dry-run
skill-manager-cli apply --yes
skill-manager-cli install --repo owner/repository --skill skill-name
skill-manager-cli uninstall --repo owner/repository --skill skill-name
```

### Kanpal MCP server

Required by: `kp-issue`, `kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`,
`kp-issue-rename`, `kp-project-new`.

The server is registered in the agent's own MCP configuration — in this
environment, `~/.pi/agent/mcp.json` inside that file's `mcpServers` map — and
its token is supplied through the `KANPAL_MCP_TOKEN` environment variable.
Neither the configuration file nor the variable is provided by this repository,
so this document cannot quote a working registration snippet; configure the
server with your Kanpal endpoint and token in whichever file your agent reads.

To verify the registration, invoke a read-only tool and look for an
authentication or authorization error rather than a data response:

```text
kanpal_get_issue {"key": "<any-issue-key>"}
```

A returned issue (or a not-found error) proves the transport and the token; an
authentication error does not. See [Troubleshooting](#5-troubleshooting).

### kb-okf MCP server

Required by: `add-knowledge` (and, through it, `ad-research` and the knowledge
step of `kp-issue-finish`).

Register the `kb-okf` server in the same MCP configuration as Kanpal. Two extra
prerequisites come from the skill itself:

- Every `kb-okf` call must pass an explicit absolute `cwd`. The skill assumes
  the Open Knowledge checkout `/Users/ansidev/projects/kb`; you need an
  equivalent checkout of your own and must pass its path.
- That `cwd` must be inside an OpenKnowledge project, i.e. it must contain
  `.ok/config.yml`, because `ok_exec` commands run relative to it.

The skill also asks you to keep the document paths it writes relative to the
KB content directory (`knowledge/`), without a `knowledge/` prefix.

### Harness-provided tools

`ask_user_question` is supplied by the agent harness, not by this repository and
not by any repository declared in `config.yaml`. It is required by
`kp-issue-new`, `kp-issue-plan`, and `kp-project-new`; on a host that lacks it,
those skills cannot collect the confirmation or clarification they are required
to obtain, and they stop instead of guessing.

### Host runtime

Required by: `kp-issue`, `kp-issue-finish`, `kp-issue-new`, `kp-issue-plan`,
`kp-issue-rename`, `kp-issue-start`.

The `kp-issue` skill owns the shared adapter bundle at
`skills/kp-issue/lib/host-runtime` (with `host-runtime.sh` and
`workspace-id-for-path.sh`) and the shared scripts at
`skills/kp-issue/scripts/` (`script.sh` and `zx-import.sh`). The `kp-issue-*`
skills route every host detection, worktree, workspace, and agent-launch
operation through the adapter CLI at `<skill-directory>/../kp-issue/lib/host-runtime`.
Installing any sibling `kp-issue-*` skill requires the `kp-issue` skill to be
co-installed, because the adapter is not copied into each skill directory. It
resolves one runtime id — `herdr-tui`, `herdr-desktop`, or `outside` — and
an unresolved runtime (`runtime: "unknown"`, error code `DETECT_FAILED`) is a
stop condition, never a reason to fall back to another host's commands.

`docs/host-runtime.md` owns the contract: detection rules, the normalized JSON
envelope, the operation-to-command mappings, the capabilities matrix, and the
error codes. Read it there; this document does not restate it.

### Shared binaries

Each is required, is installed once, and is not repeated in the per-skill
sections below.

| Binary | Required by | Why |
|---|---|---|
| `git` | `ad-review-pr`, `kp-issue`, `kp-issue-finish`, `kp-issue-plan`, `kp-issue-rename`, `kp-issue-start`, `wt-commit`, `wt-github-pr`, `wt-rebase` | branch and worktree inspection, rebase, commit, cleanup, and head-branch sync and push |
| `gh` | `wt-github-pr` | syncing the head branch and creating the PR |
| `bash` | `kp-issue-finish`, `kp-issue-plan`, `kp-issue-rename`, `kp-issue-start` | every adapter invocation is `bash <skill-directory>/../kp-issue/lib/host-runtime …` |
| `python3` | `agent-read-session`, `kp-issue-rename` | both bundled session parsers are Python scripts |
| `zoxide` | `kp-issue-plan` | the shared `skills/kp-issue/scripts/zx-import.sh` exits 1 when `zoxide` is missing, before the planning agent launches |
| `pi` | `agent-read-session` (session store), `kp-issue-plan` and `kp-issue-start` (desktop launch path) | reads Pi sessions; launches the planning/implementation agent on `herdr-desktop` |
| `opencode` | `agent-read-session` (`-a opencode`) | the adapter shells out to `opencode session export` |
| `wt` (Worktrunk) | `kp-issue-finish` (optional), `kp-issue-plan` and `kp-issue-start` (optional, via the adapter) | the adapter uses `wt` worktree commands when it is present and plain `git` otherwise |

## 3. Per-skill reference

### ad-implement

Implements a known fix or a new feature by dispatching reviewed subagents
against an isolated worktree.

Required:

- `dispatching-parallel-agents` — Main Workflow step 2 cannot dispatch fresh
  subagents per task, so independent tasks only ever run sequentially.
- `using-git-worktrees` — Subagent Workflow step 1 cannot isolate a task on its
  own branch with a clean baseline, so implementation would start in place.
- `test-driven-development` — Subagent Workflow step 2 cannot enforce
  RED-GREEN-REFACTOR, so code written before a failing test stands.
- `requesting-code-review` — Subagent Workflow step 3 cannot review a delta and
  block on critical findings, so milestones pass unreviewed.
- `finishing-a-development-branch` — Subagent Workflow step 4 cannot verify the
  checks, present merge options, or clean up the worktree, so the branch never
  lands.

Optional: none.

Setup: install the five skills from `obra/superpowers` (see
[Dependency repositories](#dependency-repositories)); four of them are currently
`uninstalled` — see [Known gaps](#4-known-gaps).

Host runtime: none.

### ad-investigate

Isolates root causes from logs with evidence before proposing fixes.

Required:

- `superpowers:systematic-debugging` — the `REQUIRED SUB-SKILL` gate at the top
  of the workflow cannot be satisfied, so no root-cause conclusion or fix may be
  proposed.

Optional: none.

Setup: install `systematic-debugging` from `obra/superpowers`. It is currently
`uninstalled` — see [Known gaps](#4-known-gaps).

Host runtime: none.

### ad-research

Researches a topic and stores the findings in the knowledge base.

Required:

- `researcher` — Workflow step 1 cannot conduct the research itself.
- `add-knowledge` — Workflow step 2 cannot persist the findings, so the run ends
  with no knowledge base result.

Inherited: `kb-okf` and the Open Knowledge checkout, through `add-knowledge`.
They show `— none` in the matrix because `ad-research` names neither; see
[kb-okf MCP server](#kb-okf-mcp-server).

Optional: none.

Setup: install `researcher` from `krzysztofdudek/ResearcherSkill` and let
`add-knowledge` be installed from this repository.

Host runtime: none.

### ad-review-pr

Reviews a pull request for correctness, completeness, and quality without
modifying code.

Required:

- `git` — Rule 3 cannot verify the branch and commit history, and Workflow
  step 1 cannot pull the remote branch.

Optional:

- `gh-axi` — Rule 4 selects the GitHub path when the git hosting provider is
  GitHub. Without the skill, that path is unavailable and the review must fall
  back to `git` only, losing host-side pull-request checks. It is currently
  `uninstalled`, so the fallback is the effective path today.

Setup: install `gh-axi` from `kunchenguid/gh-axi` if you review on GitHub.

Host runtime: none.

### add-knowledge

Adds or updates knowledge in the OpenKnowledge base.

Required:

- `kb-okf` MCP server — Rule 1 cannot reach the knowledge base at all, so the
  document search (`search`), the skill listing (`ok_skills`), the shell layer
  (`ok_exec`), the write/edit/move tools, and the `lint` and `audit` calls all
  stop. Every one of those calls must also carry an explicit absolute `cwd`;
  without it the same calls fail even though the server is registered.
- `open-knowledge` — Rule 7 makes `kb-okf lint` (and `audit` when links or
  structure changed) a blocking gate, and the skill is what defines the
  validation and the fix loop. Without it the document cannot be validated as
  clean.

Optional: none.

Setup: register `kb-okf` and point it at a checkout containing
`.ok/config.yml`; install `open-knowledge` from
`inkeep/open-knowledge-skills`. See [kb-okf MCP server](#kb-okf-mcp-server).

Host runtime: none.

### agent-read-session

Converts a stored Pi or OpenCode session into a compact chronological
transcript.

Required:

- `find` — Procedure step 1 cannot locate the session JSONL under
  `~/.pi/agent/sessions/`, so the Pi path stops.
- `python3` — Procedure steps 2 and 4 run the bundled
  `scripts/parse_pi_session.py` and `scripts/parse_opencode_session.py`, so
  neither path can produce a transcript.
- `pi` with its session store under `~/.pi/agent/sessions/` — required for
  `-a pi` (the default): no session files exist to find or parse.
- `opencode` with `session export` — required for `-a opencode`: the adapter
  calls `opencode session export` and reports a missing CLI, so no transcript is
  produced. The CLI must be a version that supports `session export`.

Optional: neither agent CLI is optional for its own path, but each agent path is
independent: `-a pi` works with only `pi`, and `-a opencode` works with only
`opencode`. The other path degrades to a clear error, not a wrong transcript.

Setup: install `python3` (and `find`, part of coreutils) system-wide; install the
`pi` and/or `opencode` CLI whose sessions you intend to read.

Host runtime: none.

### kp-issue

Single dispatch entrypoint for the `kp-issue` family: `/kp-issue <command>
<inputs>` routes `new`, `plan`, `start`, `finish`, or `rename` to its sibling
skill and owns the shared host-runtime bundle.
Single entrypoint for the kp-issue family (`/kp-issue <command> <inputs>`). It
dispatches to self-contained command files under its own `commands/`
directory and bundles its own `lib/host-runtime` adapter and scripts; the
legacy `kp-issue-*` skills remain independent until removed manually.

Required:

- `kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, `kp-issue-finish`,
  `kp-issue-rename` — Routing resolves the command to the matching sibling
  `SKILL.md` at `<skill-directory>/../kp-issue-<command>/SKILL.md`; a missing
  sibling skill cannot run that command. A missing or unknown command is
  rejected before any workflow is loaded.

Optional: none.

Setup: install `kp-issue` together with the five sibling `kp-issue-*` skills
from the local `./` block of `config.yaml`; the siblings resolve the shared
adapter and scripts at `<skill-directory>/../kp-issue/{lib,scripts}/...`.
- `kanpal` and `ask_user_question` — the routed `new`, `plan`, `start`,
  `finish`, and `rename` workflows use them for issue reads and confirmation
  gates.
- `kiro-discovery`, `kiro-spec-init`, `kiro-spec-requirements`,
  `kiro-spec-design`, `kiro-spec-tasks`, `kiro-impl`, `wt-rebase`, and
  `add-knowledge` — routed workflows delegate to these skills.
- `bash`, `git`, `python3`, `pi`, and `zoxide` — routed workflows run host,
  worktree, and script commands through the bundled adapter and scripts.

Host runtime: shared `skills/kp-issue/lib/host-runtime` (required) — the skill
owns the single adapter bundle at `skills/kp-issue/lib/` (`host-runtime`,
`host-runtime.sh`, `workspace-id-for-path.sh`) and shared scripts at
`skills/kp-issue/scripts/` (`script.sh`, `zx-import.sh`) for the family.
Co-install `kp-issue` alongside every `kp-issue-*` skill. The contract is
[`docs/host-runtime.md`](host-runtime.md).
Host runtime: vendored `lib/host-runtime` (required) — the bundled adapter and
`scripts/` are copied inside this skill; a missing adapter is a stop condition.

### kp-issue-finish

Closes out a Kanpal issue: commit, rebase, fast-forward merge, knowledge, host
cleanup, git cleanup, status.

Required:

- `kanpal` MCP server — Rules 7 and 8 and Merge workflow steps 1.3 and 8 cannot
  read or update the issue, so closeout never starts and the status is never
  closed.
- `wt-rebase` — Merge workflow step 3.2 delegates the rebase to it; the skill is
  explicitly forbidden from running `git rebase` directly, so the branch cannot
  be rebased.
- `add-knowledge` — Merge workflow step 5 records the issue's knowledge; without
  it the knowledge checklist item has no result.
- `bash` and `git` — Merge workflow steps 1 and 4–7 are shell and git
  invocations; without them no commit, merge, verification, or cleanup runs.
- the shared `skills/kp-issue/lib/host-runtime` adapter (provided by the
  co-installed `kp-issue` skill at
  `<skill-directory>/../kp-issue/lib/host-runtime`) — Merge workflow
  steps 1.5 and 6 are adapter calls. A missing adapter is reported as such, and
  the run continues with the git-only steps instead of improvising with
  `herdr`/`hc`.

Optional:

- `memory_add` and `memory_search` — Merge workflow step 5.4 saves the issue's
  lessons learned to project memory (`target: "project"`, tagged
  `lessons-learned`) and verifies they are retrievable; without them the skill
  warns, continues, and records the warning instead of blocking the closure.
- `wt` — the adapter uses `wt remove` when Worktrunk is present and plain
  `git worktree remove` plus `git branch -D` otherwise; cleanup succeeds either
  way with the same evidence.

Setup: see [Kanpal MCP server](#kanpal-mcp-server) and the dependency
repositories above. The adapter is shared from `skills/kp-issue/lib/host-runtime`
(with `workspace-id-for-path.sh`); install the `kp-issue` skill alongside
`kp-issue-finish`.

Host runtime: shared `skills/kp-issue/lib/host-runtime` (required) — operations
`detect`, `worktree-lookup`, `workspace-lookup`, `workspace-close`, and
`worktree-remove`, resolved at `<skill-directory>/../kp-issue/lib/host-runtime`
from the co-installed `kp-issue` skill. `runtime: "unknown"` is a stop
condition; a missing adapter degrades to git-only cleanup with a reported
warning; `outside` makes host cleanup N/A while git
worktree and branch cleanup stay mandatory. The contract is
[`docs/host-runtime.md`](host-runtime.md).

### kp-issue-new

Creates a Kanpal issue from a written draft, with dependencies, after an
explicit confirmation.

Required:

- `kanpal` MCP server — Workflow step 4 cannot resolve the project prefix, and
  steps 8.1–8.2 cannot create the issue or its dependency.
- `ask_user_question` — Workflow step 6 cannot obtain the mandatory draft
  confirmation, and step 10 cannot obtain the mandatory implementation decision,
  so the skill must stop rather than create an issue or start work.
- `kiro-spec-tasks` — Workflow step 2 cannot split the requirements into
  smaller issues or evaluate their priority and dependencies.
- `kp-issue-plan` — Workflow step 11 is the "Start planning" path; without
  the skill the confirmed decision cannot reach an isolated worktree.
- `kp-issue-start` — Workflow step 11 names it as the later implementation step
  once `kp-issue-plan` has prepared and the user approved; without it the
  handoff stops after planning.

Optional: none.

Setup: see [Kanpal MCP server](#kanpal-mcp-server) and
[Harness-provided tools](#harness-provided-tools); install `kiro-spec-tasks`
from `ansidev/kiro`.

Host runtime: described in prose (required) — Rule 2 routes host lifecycle work
through the shared adapter at `<skill-directory>/../kp-issue/lib/host-runtime`
and states the `unknown` stop condition. The skill calls no adapter itself; the
shared `skills/kp-issue/scripts/script.sh` wrapper sources the adapter at
`skills/kp-issue/lib/host-runtime.sh` from the co-installed `kp-issue` skill,
and `kp-issue-new` never calls host commands directly. Treat
[`docs/host-runtime.md`](host-runtime.md) as the contract.

### kp-issue-plan

Prepares an issue for implementation: isolated worktree, discovery, an approved
requirements/design/tasks specification, then `todo`.

Required:

- `kanpal` MCP server — Rules 2 and 6 and Workflow steps 1, 4, and 8 cannot load
  the issue, self-assign it, or move it to `todo`.
- `ask_user_question` — Workflow steps 5.2 and 8.5 cannot obtain the direction
  approval and the proceed decision, and step 3.3 cannot resolve an unproven
  caller identity, so planning stops instead of guessing.
- `kiro-discovery` — Workflow step 5 cannot classify the action path or produce
  the discovery brief that the next phases consume.
- `kiro-spec-init`, `kiro-spec-requirements`, `kiro-spec-design`,
  `kiro-spec-tasks` — Workflow step 6 runs them in order; a missing phase means
  no approved `spec.json`, `requirements.md`, `design.md`, or `tasks.md`, and
  Workflow step 7 then blocks the status change.
- `kp-issue-start` — Workflow step 8.5 offers it as the proceed path; without it
  the approved specification cannot be implemented.
- `git` — Workflow step 1.4 resolves the default branch, and steps 2.6 and 2.7
  verify the linked worktree and its exact branch.
- `bash` — every adapter and import invocation is a `bash …` call.
- `zoxide` — Workflow step 2.7 runs
  `<skill-directory>/../kp-issue/scripts/zx-import.sh`, which exits 1 when
  `zoxide` is missing, so the run stops before the planning agent launches.
- `pi` — required only for the `herdr-desktop` launch path in Workflow step 3,
  which starts a background Pi agent.

Optional: none.

Setup: see [Kanpal MCP server](#kanpal-mcp-server),
[Harness-provided tools](#harness-provided-tools), and the install commands for
`ansidev/kiro`; install `zoxide` and `pi` once (see
[Shared binaries](#shared-binaries)).

Host runtime: shared `skills/kp-issue/lib/host-runtime` (required) — operations
`detect`, `worktree-lookup`, `worktree-create`, `planning-context`, and
`agent-start`, resolved at `<skill-directory>/../kp-issue/lib/host-runtime`
from the co-installed `kp-issue` skill. A missing adapter or
`runtime: "unknown"` is a stop condition, and `outside` can create the worktree
but cannot launch an agent (`NO_HOST_AGENT`), so the run stops there. The
contract is
[`docs/host-runtime.md`](host-runtime.md).

### kp-issue-rename

Renames an existing Kanpal issue key: branch, worktree, host workspace,
specification folder, and tracked references.

Required:

- `kanpal` MCP server — Pre-flight verification step 3 calls
  `kanpal_get_issue` to confirm `<new-key>` exists in Kanpal; without the server
  the run stops before any artifact is renamed.
- `bash` and `git` — every adapter invocation is a
  `bash <skill-directory>/../kp-issue/lib/host-runtime …` call, and the
  pre-flight checks, spec-folder move, and tracked reference sweep are git and
  shell commands.
- `python3` — the shared adapter shells out to `python3` for its JSON handling.
- the shared `skills/kp-issue/lib/host-runtime` adapter (provided by the
  co-installed `kp-issue` skill at
  `<skill-directory>/../kp-issue/lib/host-runtime`) — Rules 2 and the
  pre-flight and rename steps route every host detection, lookup, rename, and
  workspace read through the adapter; pre-flight check 1 tests
  `<skill-directory>/../kp-issue/lib/host-runtime` for existence, and a missing
  adapter is a stop condition reported before any mutation.

Optional: none.

Setup: see [Kanpal MCP server](#kanpal-mcp-server); `bash`, `git`, and `python3`
are shared binaries (see [Shared binaries](#shared-binaries)). The adapter is
shared from `skills/kp-issue/lib/host-runtime` (with `host-runtime.sh`); install
the `kp-issue` skill alongside `kp-issue-rename`.

Host runtime: shared `skills/kp-issue/lib/host-runtime` (required) — operations
`detect`, `worktree-lookup`, `worktree-rename`, `workspace-get`, and
`workspace-rename`, resolved at
`<skill-directory>/../kp-issue/lib/host-runtime` from the co-installed
`kp-issue` skill (`worktree-rename` resolves the existing workspace and closes
the old one internally, so `workspace-lookup` and `workspace-close` reach the
host through it). A missing adapter or `runtime: "unknown"` is a stop
condition; `host_relink: "unsupported"` on `outside` is reported as the runtime
result, not a failure, while the branch and worktree rename still run with
plain git. The contract is [`docs/host-runtime.md`](host-runtime.md).

### kp-issue-start

Implements an issue inside its existing worktree, from specification through
commit and hand-off to review.

Required:

- `kanpal` MCP server — Instructions 2, 3–5 and 9–11 cannot read the issue,
  self-assign it, post the specification pointer or progress comments, or
  transition it to `in-progress`/`in-review`.
- `kiro-impl` — Instructions step 8 hands the approved specification to it and
  step 10 requires it to execute the approved tasks; without it the workflow
  stops before implementation. Published by `ansidev/kiro` in `config.yaml`.
- `git` and `bash` — the worktree gate, the adapter invocations, and the
  commit all depend on them.
- `pi` — required only for the `herdr-desktop` launch path in Instructions step
  6, which starts a background Pi agent.

Optional: none.

`HERDR_ENV` is not a prerequisite here: Rule 8 explicitly states the worktree
rule applies even when it is unset, and detection must go through the adapter
rather than an environment-variable gate.

Setup: see [Kanpal MCP server](#kanpal-mcp-server) and
[Harness-provided tools](#harness-provided-tools) if needed.

Host runtime: shared `skills/kp-issue/lib/host-runtime` (required) — operations
`detect`, `worktree-lookup`, and `agent-start`, resolved at
`<skill-directory>/../kp-issue/lib/host-runtime` from the co-installed
`kp-issue` skill. A missing adapter stops the run before the worktree gate;
`runtime: "unknown"` is a stop condition; `outside` proceeds inline without
launching an agent. The contract is
[`docs/host-runtime.md`](host-runtime.md).

### kp-project-new

Creates a Kanpal project after collecting every required input.

Required:

- `kanpal` MCP server — Workflow steps 3.1–3.3 cannot resolve the team, and step
  4 cannot create the project.
- `ask_user_question` — Rules 4 and Workflow steps 2 and 3.3 cannot collect a
  missing name, prefix, or team, so no project is created and no failure is
  reported as success.

Optional: none.

Setup: see [Kanpal MCP server](#kanpal-mcp-server) and
[Harness-provided tools](#harness-provided-tools).

Host runtime: none.

### wt-commit

Commits finished task work, either in place on a branch or by cherry-picking a
detached-HEAD worktree commit onto its base branch.

Required:

- `git` — Step 0 cannot distinguish a detached HEAD from a branch or a linked
  worktree, so neither the in-place commit path nor the cherry-pick path can
  run, and steps 1–9 cannot stage, stash, cherry-pick, or restore anything.

Optional: none.

Setup: install `git` (see [Shared binaries](#shared-binaries)).

Host runtime: none.

### wt-github-pr

Syncs the current branch with a remote head branch and opens a GitHub pull
request non-interactively.

Required:

- `git` — Workflow step 2 cannot resolve the base ref, step 3 cannot count the
  commits in `<base-ref>..HEAD` or read `git status --porcelain`, step 4 cannot
  probe the remote head branch, fetch, rebase, or push, and step 5 cannot read
  the commit subjects or the diff stat for the title and body.
- `gh` — Workflow step 1 checks `command -v gh` first and stops immediately when
  the CLI is missing, and Workflow step 5's `gh pr create` cannot open the pull
  request, so no PR is created.
- `wt-commit` — the commit gate in Workflow step 3 cannot commit an empty
  worktree when the user answers `"Yes"` to the auto-commit question, so the
  commit count stays at `0` and the skill stops before syncing or opening a pull
  request.

Optional: none.

Setup: install `gh` from `https://cli.github.com/` and `git` (see
[Shared binaries](#shared-binaries)); the sibling `wt-commit` skill is installed
from the `./` block of `config.yaml`.

Host runtime: none.

### wt-rebase

Rebases the current branch onto a base branch, resolves code conflicts, and
fixes migration file name collisions.

Required:

- `git` — the ref verification, the rebase, the conflict resolution, and the
  migration comparisons are all git invocations; without it nothing runs.

Optional: none.

`GIT_EDITOR` is not an environment dependency: Workflow step 2.5 sets
`GIT_EDITOR=true` inline on the `git rebase --continue` call so a conflicted
rebase can be continued non-interactively. Leave your own `GIT_EDITOR` alone.

Setup: install `git` (see [Shared binaries](#shared-binaries)).

Host runtime: none.

## 4. Known gaps

These are findings about the repository as configured at the verification point.
They are reported, not fixed: resolving them is out of scope for this document
and would mean changing `config.yaml` or files under `skills/`.

| Class | Dependency | Requiring skill | Observed `config.yaml` state | Consequence | Action that clears it |
|---|---|---|---|---|---|
| Required dependency installed as `uninstalled` | `dispatching-parallel-agents` | `ad-implement` | `state: uninstalled` under `obra/superpowers` | parallel dispatch is unavailable, so tasks serialise | `skill-manager-cli install --repo obra/superpowers --skill dispatching-parallel-agents` |
| Required dependency installed as `uninstalled` | `using-git-worktrees` | `ad-implement` | `state: uninstalled` under `obra/superpowers` | no isolated worktree per task | `skill-manager-cli install --repo obra/superpowers --skill using-git-worktrees` |
| Required dependency installed as `uninstalled` | `requesting-code-review` | `ad-implement` | `state: uninstalled` under `obra/superpowers` | milestones pass without a review gate | `skill-manager-cli install --repo obra/superpowers --skill requesting-code-review` |
| Required dependency installed as `uninstalled` | `finishing-a-development-branch` | `ad-implement` | `state: uninstalled` under `obra/superpowers` | the branch is never verified, merged, or cleaned up | `skill-manager-cli install --repo obra/superpowers --skill finishing-a-development-branch` |
| Required dependency installed as `uninstalled` | `systematic-debugging` | `ad-investigate` | `state: uninstalled` under `obra/superpowers` | the `REQUIRED SUB-SKILL` gate cannot be satisfied, so no fix may be proposed | `skill-manager-cli install --repo obra/superpowers --skill systematic-debugging` |
| Optional dependency unavailable as configured | `gh-axi` | `ad-review-pr` | `state: uninstalled` under `kunchenguid/gh-axi` | the GitHub review path is unavailable; the `git`-only path remains | `skill-manager-cli install --repo kunchenguid/gh-axi --skill gh-axi` |
| Local skill itself `uninstalled` | `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr` | — | `state: uninstalled` under the local `./` block | twelve of the sixteen local skills are installed; an uninstalled one is not linked into any agent skill directory, so invoking it by name fails until it is installed | `skill-manager-cli install --repo ./ --skill <name>` for each |
| Observed defect, not fixed | — | `ad-review-pr` | `skills/ad-review-output-format.md` does not exist; the file is at the repository root as `ad-review-output-format.md` | the documented output-format path cannot be read from an installed skill directory | — (a `skills/` fix, which this document does not make) |

## 5. Troubleshooting

### A Kanpal tool call fails with an authentication or authorization error

**Symptom:** `kanpal_*` tools respond with an authentication, authorization, or
invalid-token error instead of data.

**Cause:** `KANPAL_MCP_TOKEN` is absent, invalid, or revoked, or the `kanpal`
server is not registered for this agent.

**Resolution:** re-issue the token, update the agent's MCP configuration with the
new value, and restart the agent session so the server reloads its environment.
Verify by invoking a read-only tool as described in
[Kanpal MCP server](#kanpal-mcp-server).

### A `kb-okf` call fails complaining about a working directory

**Symptom:** the call reports
`Error: cwd is required for tool calls against the global MCP server…` or
`exec failed: No OpenKnowledge project found at or above <path>…`.

**Cause:** the call was made without the explicit absolute `cwd` the skill
requires, or that path is not an OpenKnowledge project.

**Resolution:** retry the same call with `"cwd": "<your-checkout>"`, where the
checkout contains `.ok/config.yml`. See [kb-okf MCP server](#kb-okf-mcp-server).

### An installed `kp-issue-*` skill reports a missing adapter

**Symptom:** the skill stops with a message that
`<skill-directory>/../kp-issue/lib/host-runtime` is missing.

**Cause:** the sibling `kp-issue` skill is not installed or linked beside the
`kp-issue-*` skill, so the shared adapter at `skills/kp-issue/lib/` cannot be
resolved. The adapter is not copied into each skill directory.

**Resolution:** install or re-link the `kp-issue` skill alongside the
`kp-issue-*` skills through `skill-manager-cli` so both directories are present.
Until then, note the documented degradation: `kp-issue-finish` continues with
git-only cleanup, while `kp-issue-plan` and `kp-issue-start` stop before any
host or worktree operation.

### A `kp-issue-*` skill stops with `runtime: "unknown"`

**Symptom:** the adapter returns `runtime: "unknown"` with error code
`DETECT_FAILED` even though the session sits inside a managed terminal UI.

**Cause:** the host signals are contradictory or incomplete — for example a
terminal-UI environment marker is set but the `herdr` binary is not on `PATH`,
or `herdr-app` is present without a working `hc`.

**Resolution:** install the missing host binary so the probe succeeds, or run the
skill outside the host. Detection rules, the exact probes, and the error codes
live in [`docs/host-runtime.md`](host-runtime.md) → *Runtime detection* and
*Error codes*; never substitute `herdr`/`hc` commands for the adapter.

### `kp-issue-plan` fails at the zoxide import step

**Symptom:** the skill stops at Workflow step 2.7 with
`Error: zoxide is not installed`, before the planning agent launches.

**Cause:** `zoxide` is not on `PATH`, and the shared
`skills/kp-issue/scripts/zx-import.sh` is a hard gate: it exits 1 and the skill
reports the worktree path.

**Resolution:** install `zoxide`, then rerun the skill so the import retries. The
worktree already exists, so the import step is re-entered rather than recreated.

### A skill the workflow names cannot be found at all

**Symptom:** a skill named as required (`researcher`, `gh-axi`, a `kiro-*`
skill) is not available to the agent.

**Cause:** no repository declared in `config.yaml` publishes it, or it is
declared with `state: uninstalled`, so it is not linked into the agent's skill
directory.

**Resolution:** add the publishing repository to `config.yaml` when it is
missing, then run
`skill-manager-cli install --repo <owner>/<repository> --skill <name>` and
`skill-manager-cli apply`.

## 6. Maintenance

`ls skills/` is the command that reproduces the inventory; a matrix row and a
`###` heading must match exactly one directory name.

Re-verify this document — and update the stamp in the header — when any of
these happens:

- a skill directory is added to, renamed in, or removed from `skills/`;
- a skill's `SKILL.md` starts or stops naming an MCP tool, sibling skill, CLI
  binary, or environment variable;
- a `state:` value in `config.yaml` changes, or a dependency repository is added
  or removed;
- `docs/host-runtime.md` changes its detection rules, its `unknown` stop
  condition, or its runtime ids;
- `README.md` or `AGENTS.md` is restructured such that the link to this document
  disappears.

Re-verifying means re-running the checks this document was written against: the
16 headings and 16 matrix rows against `ls skills/`, every documented identifier
against its `SKILL.md`, every `state:` claim against `config.yaml`, and both
links against their targets. Then update the base commit and the date in the
stamp. No script, CI job, or lint rule is added for this — verification stays a
review step by design.
