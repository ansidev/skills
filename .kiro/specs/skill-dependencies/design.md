# Design Document: skill-dependencies

## Overview

**Purpose**: This feature delivers one consultable prerequisite reference for the 13 local skills, so a user or agent can determine "can I run this skill yet?" before invoking it rather than recovering from a mid-workflow failure.
**Users**: Repository users (who install skills through `skill-manager-cli`), agents operating in any configured host, and maintainers reviewing changes to `skills/` or `config.yaml`.
**Impact**: Adds `docs/skill-dependencies.md` and two one-link edits. No file under `skills/` changes, no install state changes, no behavior changes, no automation added.

### Goals

- A single document that answers, per skill, what must exist first — reachable from `README.md` and `AGENTS.md` in one hop.
- Claims that are traceable: every dependency line points at the skill text that requires it, and every install-state claim points at `config.yaml`.
- Actionable setup: each required dependency is paired with a command or procedure a reader can execute, using this repository's documented syntax.
- Visible mismatch: the gap table names every place where `config.yaml` does not satisfy a skill's stated requirement, including the four Superpowers skills `ad-implement` needs.
- Fast recovery: each troubleshooting entry matches an observable symptom to a cause and a resolution.

### Non-Goals

- Fixing `config.yaml` install states, `skills/` content, or any defect the audit surfaces (including `ad-review-pr`'s stale output-format path).
- Documenting the prerequisites of non-local skills declared in `config.yaml` (Superpowers, Kiro, Open Knowledge, Stitch, Orca, Worktrunk, and the rest), except where a local skill consumes one.
- Lint, CI, generation scripts, or frontmatter metadata requirements.
- Restating the host-runtime contract, detection order, envelope shape, capabilities matrix, or operation-to-command mappings owned by `docs/host-runtime.md`.
- Guaranteeing the document stays current; a verification stamp plus revalidation triggers is the agreed limit.

## Boundary Commitments

### This Spec Owns

- The content, structure, and accuracy of `docs/skill-dependencies.md`.
- The required-vs-optional classification of each documented dependency, and the evidence behind it.
- The link placement in `README.md` and `AGENTS.md`.
- The list of known gaps, as a report about `config.yaml` state at the verification point.

### Out of Boundary

- Any edit under `skills/`, including `SKILL.md`, scripts, and vendored `lib/host-runtime*` copies.
- Any edit to `config.yaml`, including flipping `state:` values.
- The host-runtime contract; `docs/host-runtime.md` is read-only for this spec.
- Install-state machinery (that is `docs/specs/ASK-14/`'s boundary) and host-runtime integration (`ASK-3`, `ASK-4`, `ASK-5`).
- Repairing the `ad-review-pr` output-format path defect or the adapter-copy divergence.

### Allowed Dependencies

- Read: `skills/**/SKILL.md`, `skills/*/scripts/*`, `skills/lib/host-runtime.sh` and its vendored copies, `config.yaml`, `docs/host-runtime.md`, `README.md`, `AGENTS.md`.
- Link to: `docs/host-runtime.md`, `config.yaml`, `README.md`.
- Use the documented `skill-manager-cli` syntax (`apply`, `apply --dry-run`, `apply --yes`, `install --repo … --skill …`, `uninstall --repo … --skill …`) as quoted setup commands.
- Use `git rev-parse --short HEAD`, `date -u`, and `ls skills/` to produce the verification stamp.

### Revalidation Triggers

- A skill directory is added to, renamed in, or removed from `skills/`.
- A skill's `SKILL.md` starts or stops naming an MCP tool, sibling skill, CLI binary, or environment variable.
- A `state:` value in `config.yaml` changes, or a dependency repository is added.
- `docs/host-runtime.md` changes its detection rules, its `unknown` stop condition, or its runtime ids.
- `README.md` or `AGENTS.md` is restructured such that the link's anchor disappears.

## Architecture

### Architecture Pattern & Boundary Map

Selected pattern: **single reference document with a layered reading order** — scan (matrix) → shared setup → per-skill detail → gaps → recovery. The document is the only artifact; there is no generator, no index file, and no per-skill file. Markdown headings are the navigation mechanism, so each skill gets exactly one `###` heading whose text is the skill's directory name.

```text
docs/skill-dependencies.md
├── Purpose + scope + legend + verification stamp
├── §1 Summary matrix            (13 rows × 5 dependency columns + skill)
├── §2 Shared prerequisites      (Kanpal MCP, kb-okf MCP, skill repos, CLI, host runtime)
├── §3 Per-skill reference       (13 sections, one per skill dir, fixed sub-headings)
├── §4 Known gaps                (requirement vs config state; reported, not fixed)
├── §5 Troubleshooting           (symptom → cause → resolution)
└── §6 Maintenance               (what invalidates the stamp)
```

Existing patterns preserved: `AGENTS.md`'s inline `(see docs/host-runtime.md)` link style; `README.md`'s fenced `shellscript` code blocks; `config.yaml`'s `state:` vocabulary, quoted verbatim rather than paraphrased.

### Technology Stack

| Layer | Choice | Role in Feature | Notes |
|-------|--------|-----------------|-------|
| Documentation | Markdown + GitHub-flavored tables | Single reference doc | No site generator exists in the repo; plain relative links |
| Tooling | `skill-manager-cli` | Setup commands quoted in the doc | External binary; syntax taken from `README.md` lines 11–33 |
| Verification | `git`, `date -u`, `ls`, `grep` | Produce and re-check the stamp | Manual, no script committed |

### Why no diagrams

No non-trivial flow exists: the feature produces prose and two links. System-flow and data-model sections are omitted deliberately; the only structural detail worth drawing is the document anatomy above.

## Content Contracts

These are the authoritative contents the implementation must reproduce. Evidence lines are for review; the published document may cite them more loosely, but must not contradict them.

### Summary matrix format

One table, one row per skill, columns: `Skill | MCP servers & tools | Sibling skills | CLI tools | Env vars | Host runtime`. Column order matches the issue's requested categories, and no cell is ever blank.

Cell forms are an exhaustive, closed set:

- `name (required)` — one dependency, required; up to two names may share a cell, comma-separated, each carrying its own marker.
- `name (optional)` — one dependency, optional.
- `— none` — the skill has no dependency in that category, so "none" is distinguishable from "not investigated" (3.4).

The Host runtime column uses two fixed forms and no others: `vendored lib/host-runtime (required)`, `described in prose (required)`; otherwise `— none`.

Matrix cells are **identifier-only**. Adapter operation lists, vendoring nuance, stop conditions, inheritance clauses ("inherits X through Y"), and every explanation belong to the per-skill section, never to the matrix. A dependency obtained only through another skill shows `— none` in the matrix cell, and the per-skill section states the inheritance.

The table below is the **per-skill detail source** published under §3, not the matrix: it deliberately carries the prose the matrix omits. A matrix cell is derived from its row by keeping names and markers only.

### Inventory and verification stamp

`ls skills/` reports 13 skill directories plus the shared `lib/` directory. `lib/` is the vendored adapter source, is not a skill, and never receives a matrix row or a `###` heading.

The stamp line reads exactly: `Verified against base commit <short-sha> on <YYYY-MM-DD> (UTC) — inventory reproduced with ls skills/.` It deliberately names the base commit the inventory was checked against, i.e. the authoring-time `git rev-parse --short HEAD`, which does not contain this document. The stamp check is therefore that the sha and UTC date match the authoring session's base commit; no check may require the sha to be the commit that adds this file.

If a skill a claim refers to is absent from `skills/`, its row and heading are published with the literal text `absent from skills/` and the claim is marked unverifiable, per 2.3. At the stamp there is no absent skill.

### Per-skill content contract

Each row is authoritative for the identifiers a per-skill section must publish. The evidence suffix (`path:line`) proves each identifier has a source occurrence and supplies the step or rule label used by the failure-step rationale below.

| Skill | MCP servers & tools | Sibling skills | CLI tools | Env vars | Host runtime |
|---|---|---|---|---|---|
| `ad-implement` | — none | `dispatching-parallel-agents` (required), `using-git-worktrees` (required), `test-driven-development` (required), `requesting-code-review` (required), `finishing-a-development-branch` (required) — all named as step labels; `SKILL.md:15,19,21,23,25` | — none | — none | — none; no `lib/`, no scripts |
| `ad-investigate` | — none | `superpowers:systematic-debugging` (required, named `**REQUIRED SUB-SKILL:**`; `SKILL.md:31`) | — none | — none | — none |
| `ad-research` | — none directly; inherits `kb-okf` through `add-knowledge` (`SKILL.md:23-24`) | `researcher` (required, Workflow 1), `add-knowledge` (required, Workflow 2); `SKILL.md:23-24` | — none | — none | — none |
| `ad-review-pr` | — none | `gh-axi` (optional, GitHub hosts only; Rule 4; `SKILL.md:14`); the `git`-only path otherwise | `git` (required; `SKILL.md:14`) | — none | — none |
| `add-knowledge` | `kb-okf` MCP (required): `search`, `ok_skills`, `ok_exec`, write/edit/move tools, `lint`, `audit`; `SKILL.md:15-16,23,26,30` | `open-knowledge` (required for the lint/audit gate; `SKILL.md:23`) | — none | — none | — none |
| `agent-read-session` | — none | — none | `python3` (required, both parsers; `SKILL.md:43,51`), `find` (required; `SKILL.md:37`), `pi` session store under `~/.pi/agent/sessions/` (required for `-a pi`; `SKILL.md:14,34`), `opencode` CLI with `session export` (required for `-a opencode`; `SKILL.md:15,54`) | — none | — none |
| `kp-issue-finish` | `kanpal` MCP (required): `kanpal_get_issue`, `kanpal_update_issue` (`SKILL.md:44-45`); `kb-okf` through the `add-knowledge` step (`SKILL.md:103`) | `wt-rebase` (required; `SKILL.md:95-96`), `add-knowledge` (required; `SKILL.md:103`) | `bash` (required), `git` (required), `wt` (optional; the adapter falls back to plain git; `SKILL.md:108`) | — none read directly | Vendored `lib/host-runtime` (+ `lib/workspace-id-for-path.sh`); ops `detect`, `worktree-lookup`, `workspace-lookup`, `workspace-close`, `worktree-remove` (`SKILL.md:59,68,82,104,108`); `unknown` = stop, a missing adapter degrades to git-only cleanup, `outside` = no host cleanup but git cleanup still mandatory |
| `kp-issue-new` | `kanpal` MCP (required): `kanpal_get_project`, `kanpal_create_issue`, `kanpal_add_dependency` (`SKILL.md:32,40-41`); host `ask_user_question` tool (required; `SKILL.md:34,38,43`) | `kiro-spec-tasks` (required; `SKILL.md:30`), `kp-issue-plan` (required on confirmation; `SKILL.md:44,48`), `kp-issue-start` (later step; `SKILL.md:44`) | — none | — none | Adapter described in prose, **not vendored** (`SKILL.md:15`); `unknown` = stop condition stated in the text |
| `kp-issue-plan` | `kanpal` MCP (required): `kanpal_get_issue`, `kanpal_get_me`, `kanpal_assign_issue`, `kanpal_update_issue` (`SKILL.md:27,31`); host `ask_user_question` tool (required) | `kiro-discovery`, `kiro-spec-init`, `kiro-spec-requirements`, `kiro-spec-design`, `kiro-spec-tasks` (all required in sequence); `kp-issue-start` (gated next step) | `git` (required; `SKILL.md:43,55-56`), `bash` (required), `zoxide` (required via `scripts/zx-import.sh`, which exits 1 when absent; `SKILL.md:57-63`), `pi` (required for the desktop launch path; `SKILL.md:99`) | — none read directly | Vendored `lib/host-runtime`; ops `detect`, `worktree-lookup`, `worktree-create`, `planning-context`, `agent-start` (`SKILL.md:49-50,53,72-73,85,99`); missing adapter or `unknown` = stop; `outside` cannot launch (`NO_HOST_AGENT`) |
| `kp-issue-start` | `kanpal` MCP (required): `kanpal_get_issue`, `kanpal_update_issue`, `kanpal_assign_issue`, `kanpal_get_me` (`SKILL.md:16-17,72`) | `spec-driven-development` (required, always-on; `SKILL.md:50,65,76`; declared in no `config.yaml` repository) | `git` (required), `bash` (required), `pi` (required for the desktop launch path) | — none required; `HERDR_ENV` explicitly must **not** be used as a gate (`SKILL.md:22`) | Vendored `lib/host-runtime`; ops `detect`, `worktree-lookup`, `agent-start` (`SKILL.md:20,44,104`); missing adapter or `unknown` = stop; `outside` proceeds inline |
| `kp-project-new` | `kanpal` MCP (required): `kanpal_get_team`, `kanpal_list_teams`, `kanpal_create_project` (`SKILL.md:33-36`); host `ask_user_question` tool (required; `SKILL.md:16,31,35`) | — none | — none | — none | — none |
| `wt-commit` | — none | — none | `git` (required; `SKILL.md:13,21,27`) | — none | — none |
| `wt-rebase` | — none | — none | `git` (required; `SKILL.md:19-22,50-56`) | `GIT_EDITOR` set inline for rebase continuation (not read from the environment; `SKILL.md:67`) | — none |

### Failure-step rationale (authoritative)

Each per-skill section states, for every listed dependency, the workflow step that fails when it is absent, in the form `<dependency> — <step/rule label> cannot <action>: <consequence>`. The labels come from the evidence lines above; the implementer copies these rationales rather than inventing them.

- `ad-implement` — `dispatching-parallel-agents` (Main Workflow 2) cannot dispatch parallel subagents, so independent tasks serialise; `using-git-worktrees` (Subagent Workflow 1) cannot isolate a task on its own branch; `test-driven-development` (Subagent Workflow 2) cannot enforce RED-GREEN-REFACTOR, so pre-test code stands; `requesting-code-review` (Subagent Workflow 3) cannot review a delta, so milestones pass unreviewed; `finishing-a-development-branch` (Subagent Workflow 4) cannot verify checks or clean up the worktree, so the branch never lands.
- `ad-investigate` — the `REQUIRED SUB-SKILL` gate at `SKILL.md:31` cannot be satisfied, so no root-cause conclusion or fix may be proposed.
- `ad-research` — Workflow 1 cannot conduct the research; Workflow 2 cannot persist findings to the knowledgebase.
- `ad-review-pr` — optional: Rule 4 selects the GitHub path and it is unavailable, so the skill must fall back to `git` only and loses host-side PR checks (`gh-axi` absent).
- `add-knowledge` — Rule 1 cannot reach the KB at all, so search, write, move, `lint`, and `audit` all stop, and the `open-knowledge` validation gate at `SKILL.md:23` cannot be satisfied.
- `agent-read-session` — `pi` path: `find` locates no session file and `python3 scripts/parse_pi_session.py` cannot parse; `opencode` path: the `opencode session export` call cannot run, so no transcript is produced.
- `kp-issue-finish` — Steps 1–2 cannot read or update the issue, so closeout never starts; Step 3 cannot rebase without `git`/`wt-rebase`; Steps 4–8 cannot look up, close, or remove the host workspace and worktree, and cannot record knowledge via `add-knowledge` (`SKILL.md:103`).
- `kp-issue-new` — Step 4 cannot resolve the project, Steps 6–9 cannot collect the mandatory `ask_user_question` confirmation or create the issue and its dependency, and Step 10 cannot gate implementation.
- `kp-issue-plan` — Step 2 cannot load the issue, Steps 4–7 cannot detect the runtime, look up, or create the worktree, and the `zoxide` import at `SKILL.md:57-63` stops the run before planning; Step 8 cannot launch the planning agent.
- `kp-issue-start` — Steps 2–5 cannot read, assign, or transition the issue; without the vendored adapter Step 6 stops before the worktree gate; without `spec-driven-development` the always-on policy at `SKILL.md:50,65` cannot be executed, so all three phases of `SKILL.md:87` are skipped and the completion rule at `SKILL.md:25` is violated.
- `kp-project-new` — Steps 2–4 cannot collect the missing inputs or resolve the team, so no project is created and no failure is reported as success.
- `wt-commit` — Step 0 cannot tell a detached-HEAD worktree from the main branch, so neither the cherry-pick path nor the in-place commit path can run.
- `wt-rebase` — the ref checks and every rebase command need `git`, and a conflicted rebase cannot be completed non-interactively without the inline `GIT_EDITOR` at `SKILL.md:67`.

### Shared prerequisites section

1. **`skill-manager-cli`** — the installer itself; external, "install if needed" per `README.md:11`.
2. **Kanpal MCP server** — registration lives in the agent's MCP configuration (for this environment, `~/.pi/agent/mcp.json`), token supplied through `KANPAL_MCP_TOKEN`. Neither the file nor the variable appears anywhere in the repository, so the section marks this as environment-provided, states the verification step (invoke a read-only tool such as `kanpal_get_issue` and check for an auth error), and does not fabricate a config snippet the repo cannot validate.
3. **`kb-okf` MCP server** — required by `add-knowledge`. Two extra prerequisites: an Open Knowledge checkout that the tool calls reach through a required absolute `cwd` argument, and that checkout containing `.ok/config.yml`. The document names the path the skill assumes (`/Users/ansidev/projects/kb`) and states that the reader must have an equivalent checkout, because the path is the skill's assumption rather than a repo fact.
4. **Dependency repositories in `config.yaml`** — exactly the repositories a local skill consumes: `obra/superpowers` (five named skills plus `systematic-debugging`), `ansidev/kiro` (`kiro-spec-tasks`), `krzysztofdudek/ResearcherSkill` (`researcher`), `kunchenguid/gh-axi` (`gh-axi`), and `./` (the 13 local skills). No other repository is named, because no local skill consumes one. State that `state` defaults to `installed` and quote the `install`/`uninstall` syntax.
5. **Host runtime** — one paragraph plus link: the adapter contract, the runtime ids, and the fact that an unresolved runtime is a stop condition for the `kp-issue-*` skills. No detection table, no envelope, no capabilities matrix, no command mappings.
6. **Host-provided tools** — `ask_user_question` is supplied by the agent harness, not by this repository or any declared marketplace; readers on a host without it cannot complete `kp-issue-new`, `kp-issue-plan`, or `kp-project-new`.

### Known gaps section

Reported as findings with a "reported, not fixed" statement. Each row: dependency, requiring skill, observed `config.yaml` state, consequence, action that installs it.

| Class | Entries |
|---|---|
| Required dependency installed as `uninstalled` | `dispatching-parallel-agents`, `using-git-worktrees`, `requesting-code-review`, `finishing-a-development-branch` (for `ad-implement`); `systematic-debugging` (for `ad-investigate`) |
| Optional dependency unavailable as configured | `gh-axi` (for `ad-review-pr`; the GitHub path is unavailable, `git`-only path remains) |
| Required dependency declared nowhere | `spec-driven-development` (for `kp-issue-start`; `SKILL.md:50,65,76`) |
| Local skill itself `uninstalled` | `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr` (nine of thirteen local skills are installed) |
| Observed defect, not fixed | `ad-review-pr` points at `skills/ad-review-output-format.md`; the file is at the repository root |

#### Dependency with no configured source: `spec-driven-development`

`kp-issue-start` names `spec-driven-development` as always-on (`SKILL.md:50,65,76`), yet no configured repository in `config.yaml` publishes it. Requirement 6.2's "action that installs it" is therefore published as this exact three-step template, with the repository slot unresolved:

1. add the publishing repository under `skills:` in `config.yaml`;
2. run `skill-manager-cli install --repo <owner>/<repository> --skill spec-driven-development`;
3. run `skill-manager-cli apply --dry-run` to confirm the link plan.

The document states that step 1 cannot be completed from repository evidence alone, so the dependency is *unrunnable as configured* rather than unrecoverable, and it must not invent an owner/repository. This satisfies 4.3: the action is executable, and what repo evidence cannot supply is stated instead of fabricated.

### Troubleshooting section

Each entry: **Symptom → Cause → Resolution**.

1. Kanpal tool call fails with an authentication or authorization error → `KANPAL_MCP_TOKEN` absent, invalid, or revoked → re-issue the token, update the agent's MCP configuration, restart the agent session.
2. A `kb-okf` call fails complaining about a working directory → the tool was called without the required absolute `cwd` (or the target checkout is missing) → supply the checkout path; confirm `.ok/config.yml` exists there.
3. An installed `kp-issue-*` skill reports a missing adapter → the installed skill directory lacks its vendored `lib/host-runtime` → reinstall or re-link the skill through `skill-manager-cli`, and note that `kp-issue-finish` degrades to git-only cleanup while `kp-issue-plan`/`kp-issue-start` stop.
4. A `kp-issue-*` skill stops reporting `runtime: "unknown"` while the session sits inside a managed terminal UI → the host binary the adapter probes is missing or incomplete on `PATH` → install the missing binary, or run the skill outside the host. This entry names the symptom and links to `docs/host-runtime.md` → *Runtime detection* for the probes and error codes; it must not re-derive them.
5. `kp-issue-plan` fails at the zoxide import step → `zoxide` is not installed → install `zoxide` and rerun the skill; the import is a hard gate before planning.
6. A skill the workflow names cannot be found at all → no configured repository declares it (for example `spec-driven-development`) → add the publishing repository to `config.yaml`, run `skill-manager-cli install --repo <owner>/<repository> --skill <name>`, and note that the owner/repository cannot be derived from this repository's evidence.

## File Structure Plan

### Created

- `docs/skill-dependencies.md` — the entire feature. Single responsibility: state prerequisites per local skill, shared setup, gaps, recovery. Sections exactly as in the architecture diagram.

### Modified

- `README.md` — add one short `### Skill dependencies` subsection at the end of `## Manage skills` (after the `install`/`uninstall` command block, before `## Skill desired state`), containing one sentence and a relative link to `docs/skill-dependencies.md`, so the link sits inside the section that covers installing and managing skills (Requirement 1.2). All existing lines are preserved verbatim; the change is additive only.
- `AGENTS.md` — extend the existing `docs/` layout bullet (line 13) or add one bullet in `## Layout` linking `docs/skill-dependencies.md`; keep the existing `docs/host-runtime.md` reference intact.

`.kiro/specs/skill-dependencies/` (this spec) is a byproduct of the workflow, not part of the feature's deliverable surface, but it ships in the same change.

## Requirements Traceability

| Requirement | Realized by |
|---|---|
| 1.1 | §3 per-skill reference; §1 matrix |
| 1.2, 1.3, 1.4 | `README.md` and `AGENTS.md` link edits (File Structure Plan) |
| 1.5 | §1 matrix row per skill + one `###` heading per skill |
| 2.1 | Fixed inventory of 13 rows/headings (Content Contracts) |
| 2.2 | Verification stamp line text and its base-commit label (Inventory and verification stamp) |
| 2.3 | Inventory statement naming the `ls skills/` check, excluding `lib/`, and fixing the `absent from skills/` wording |
| 3.1–3.5 | Summary matrix format + closed cell-form set |
| 4.1, 4.2 | Per-skill content contract (identifiers + `path:line`) and Failure-step rationale (one entry per dependency) |
| 4.3 | Setup commands from `README.md` and §2, plus the unresolved-source template in Known gaps for `spec-driven-development` |
| 4.4 | Optional markers (`gh-axi`, `wt`, `outside` handling) |
| 4.5 | Host-runtime column + per-skill runtime paragraph linking `docs/host-runtime.md` |
| 4.6 | Boundary Commitment "Out of Boundary" (no `skills/` edits) |
| 5.1, 5.2, 5.3 | §2 items 2, 3, 4 |
| 5.4, 5.5 | §2 item 5 (link + `unknown` stop condition, no restatement) |
| 5.6 | §3 sections reference §2 instead of repeating setup |
| 6.1–6.3 | Known gaps table |
| 6.4 | Known gaps preamble ("reported, not fixed") |
| 7.1–7.5 | Troubleshooting entries 1–6 in symptom/cause/resolution form |
| 8.1 | Per-skill content contract carries evidence lines |
| 8.2 | Research decision "Required versus optional classification rule" |
| 8.3 | Boundary Commitments; Testing Strategy check `git status --porcelain skills/ config.yaml` |
| 8.4 | Non-Goals; no script or workflow file added |
| 8.5 | File Structure Plan "Modified" constraints |

## Testing Strategy

Documentation feature: verification is inspection plus diff discipline, not unit tests.

### Content verification (manual, per review)

- `ls skills/` output equals the 13 headings and 13 matrix rows, with exact directory names.
- Every MCP tool name, sibling skill name, CLI binary, and environment variable in the document also appears in the corresponding `skills/<skill>/SKILL.md`; no documented identifier lacks a source occurrence.
- Every `state:` claim in the gap table matches the corresponding `config.yaml` `name:` block.
- Every setup command matches `README.md`'s documented syntax; no invented flag.
- `grep -n 'HERDR_ENV\|herdr-app\|hc server status\|envelope' docs/skill-dependencies.md` returns only contextual mentions that point at `docs/host-runtime.md`, never a re-derived detection table.

### Link verification

- `grep -n 'skill-dependencies' README.md AGENTS.md` finds exactly the added links, and `README.md`/`AGENTS.md` diffs contain only added lines.
- Relative link resolves from the repository root (`docs/skill-dependencies.md` exists).

### Scope verification

- `git status --porcelain skills/` is empty.
- `git status --porcelain config.yaml` is empty.
- No new file outside `docs/` (plus spec files) is added.
- `python3 -m unittest discover -s tests -p 'test_*.py'` still passes unchanged, confirming no test-coupled behavior moved.

### Stamp verification

- The "Verified against" short sha equals `git rev-parse --short HEAD` captured at authoring time — the base commit, which does not contain this document — and the date equals the authoring date in UTC. The line carries the literal label `base commit` so it cannot be read as "the commit that added this file".
- `ls skills/` yields 13 skill directories plus `lib/`, and every matrix row and `###` heading matches exactly one directory name.

## Maintenance

The document names its own invalidation triggers (identical to the Revalidation Triggers list) and the command that reproduces the inventory (`ls skills/`). Re-verifying means re-running the content verification checks above against the current `skills/` and `config.yaml`, then updating the stamp. No automation is added, by non-goal.
