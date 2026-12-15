# Brief: retired-spec-dependency-cleanup

## Problem

`spec-driven-development` is retired, but two files still describe it as a
mandatory part of the issue workflow, so an agent following `kp-issue-start`
is told to execute a skill it cannot load, and a reader of
`docs/skill-dependencies.md` is told to install one that no configured
repository publishes.

The pain is concrete on both sides:

- **Agent side** — `kp-issue-start` Rule 11 makes completion conditional on
  "all 3 phases" of a skill that is not installed; Instructions steps 8–10 order
  the agent to run those phases before any implementation. An agent that follows
  the letter of the skill must either fabricate phases it cannot execute or stop.
- **Reader side** — the `kp-issue-start` row, §3 required list, Known-gaps row,
  the dedicated "Dependency with no configured source" section, and a
  troubleshooting entry all spend attention on a dependency that can never be
  satisfied, and the setup line sends the reader to add a publishing repository
  that does not exist.

Specification work now happens during planning, not during start:
`kp-issue-plan` runs `kiro-discovery` → `kiro-spec-init` →
`kiro-spec-requirements` → `kiro-spec-design` → `kiro-spec-tasks` and only moves
an issue to `todo` after requirements, design, and tasks are generated and
approved.

## Current State

Verified on branch `ASK-7` at `f81e268`.

**`spec-driven-development` is retired.** `config.yaml` declares no repository
that publishes it and no entry for it; it is absent from `~/.agents/skills` and
`~/.pi/agent/skills`; `grep -rn spec-driven-development . --exclude-dir=.git`
(excluding `docs/specs/`) returns 18 lines in exactly two files.

**`skills/kp-issue-start/SKILL.md`** (1 skill file, 12 numbered Rules), six
sites:

| Line | Site | Current text |
|---|---|---|
| 25 | Rule 11 (completion enforcement) | completion list includes "spec-driven-development (all 3 phases)" and forbids stopping "after Phase 1 of spec-driven-development" |
| 50 | Skill selection policy, always-on bullet | lists `spec-driven-development` next to project rules and safety rules |
| 65 | Skill selection policy, MANDATORY line | "complete the skill selection policy BEFORE calling `spec-driven-development`" |
| 76–83 | Instructions step 8 | "MUST use skill `spec-driven-development`" plus a CRITICAL sub-block enumerating three phases, "Do NOT skip phases" |
| 85 | Instructions step 9 | "output of phase 1 … (`Requirements Gathering`) MUST be updated back to … kanpal issue comments" |
| 87–94 | Instructions step 10 | "Execute the complete `spec-driven-development` workflow" with the three phases and a "Post Phase 1 output to kanpal issue comments" sub-step |

**`docs/skill-dependencies.md`** (672 lines), twelve lines in seven places:

| Line | Site |
|---|---|
| 51 | verification stamp (`base commit 34dce11`, 2026-12-15) — must be refreshed after the edit |
| 72 | summary matrix, `kp-issue-start` row, Sibling skills column = `spec-driven-development` (required) |
| 451–456 | §3 `kp-issue-start` → Required bullet citing the skill and its consequence, with a Known-gaps cross-reference |
| 468–470 | §3 `kp-issue-start` → Setup line: "install `spec-driven-development` once a repository that publishes it is declared in `config.yaml`" |
| 549 | §4 Known-gaps row "Required dependency declared in no configured repository" |
| 553–566 | §4 subsection "Dependency with no configured source: `spec-driven-development`" (3-step procedure plus "owner and repository are deliberately left unresolved") |
| 633–647 | §5 troubleshooting "A skill the workflow names cannot be found at all" — names `spec-driven-development` in the symptom list and again in the final resolution sentence pointing at the Known-gaps anchor |

**Two adjacent defects found while grounding this brief** (both approved for
inclusion):

1. `docs/skill-dependencies.md` line 464 states "Rule 22 explicitly states the
   worktree rule applies even when it is unset". `kp-issue-start` has 12 Rules;
   the worktree rule is Rule 8. The sentence sits inside the section being
   rewritten.
2. The ASK-7 issue text names `skills/skills/kp-issue-start/SKILL.md` and an
   acceptance grep over `skills/skills docs/skill-dependencies.md`. The real
   layout is `skills/<name>/SKILL.md` at the repository root (this checkout is
   `/…/worktrees/skills/ASK-7`, whose root already ends in `skills/`), so the
   literal path and grep in the issue match nothing.

## Desired Outcome

`grep -rn spec-driven-development skills docs/skill-dependencies.md` returns no
match, and both files describe the workflow that actually exists:

- `kp-issue-start` drives assign → worktree gate → skill selection → implement
  the specification approved during `kp-issue-plan` → validation → commit →
  `in-review`, and its completion rule depends only on steps the skill can run.
- A missing or unapproved specification is still an explicit stop, handled by
  naming the artifact (`docs/specs/<feature>/spec.json`) and the approval gate
  rather than by silently skipping specification work.
- `docs/skill-dependencies.md` shows `— none` for `kp-issue-start` sibling
  skills, lists only `kanpal`, `bash`, `git`, `pi`, and the vendored
  `lib/host-runtime` as its prerequisites, drops the Known-gaps row and the
  dedicated section, keeps every other real gap in the table, and carries a
  refreshed verification stamp.

## Approach

Chosen: **surgical in-place rewrite** (approach A from discovery). Delete every
`spec-driven-development` cell, bullet, section, and cross-reference; rewrite
Rule 11 and Instructions steps 8–10 in place so they implement the specification
produced during planning; refresh the stamp.

Why: the diff stays reviewable line-by-line against the acceptance criteria, the
document's reading order and anchor structure are preserved, no numbering that
other documents quote is disturbed, and no new file or tooling is introduced.

Rejected: restructuring the `kp-issue-start` Rules/Instructions and adding a
"Specification handoff" subsection (approach B). It multiplies review surface and
changes rule numbers that `docs/skill-dependencies.md` and the ASK-6 spec quote
by number.

Rejected: adding a grep-based regression test (approach C). ASK-6 explicitly
placed lint/CI/validation tooling out of scope for this document, and the issue
does not ask for it.

Rejected: Path B (no spec, direct implementation). The change rewrites workflow
enforcement rules and 12 lines of a 672-line reference document; direct
implementation would give `/kp-issue-start` no approved specification to consume.

## Scope

- **In**: `skills/kp-issue-start/SKILL.md` — Rule 11, the always-on bullet, the
  MANDATORY line, and Instructions steps 8–10.
- **In**: `docs/skill-dependencies.md` — matrix row 72, §3 `kp-issue-start`
  Required list and Setup line, Known-gaps row 549, subsection 553–566,
  troubleshooting 633–647, the stale "Rule 22" reference, and the verification
  stamp at line 51.
- **Out**: `docs/specs/skill-dependencies/**` and `docs/specs/issue-planning-recursion/**`
  — historical spec artifacts, kept as the record of what was true when ASK-6
  and ASK-4 were delivered.
- **Out**: restoring the retired skill, or adding a publishing repository for it
  to `config.yaml`.
- **Out**: dependency declarations of any other local skill, and the install
  state of anything.
- **Out**: new lint, test, or CI enforcement of the reference-free property.
- **Out**: `docs/host-runtime.md`, `README.md`, `AGENTS.md`, and every other
  `skills/**/SKILL.md`.

## Boundary Candidates

- **The `kp-issue-start` workflow contract**: which steps the skill guarantees,
  and what the completion rule is allowed to depend on.
- **The specification handoff contract**: how an implementation agent finds and
  validates the specification produced during planning, and what it does when
  that specification is missing or unapproved.
- **The dependency reference for `kp-issue-start`**: one matrix row, one §3
  entry, its setup and host-runtime paragraphs, and the absence of any Known-gaps
  or troubleshooting claim about a retired skill.

## Out of Boundary

- Whether `kp-issue-start` should post requirements back to the Kanpal issue as a
  comment. Removing the phase-1 requirement from the workflow does not by itself
  mandate or forbid a comment; the specification must state the resulting
  behaviour explicitly instead of leaving a comment step attached to a deleted
  phase.
- Any change to `kp-issue-plan`, `kp-issue-finish`, `kp-issue-new`, or the Kiro
  skills. `kp-issue-plan` already runs discovery and spec generation and needs no
  edit for this issue.
- Re-verifying every other claim in `docs/skill-dependencies.md`. The stamp
  refresh covers the checks the document's own Maintenance section lists; it is
  not a re-audit of the whole matrix.

## Upstream / Downstream

- **Upstream**: the planning workflow shipped by `kp-issue-plan` (discovery →
  spec init → requirements → design → tasks, gated to `todo` on approval); the
  spec format in `docs/settings/templates/specs/` and the `spec.json` approval
  map used by `docs/specs/skill-dependencies/spec.json`.
- **Downstream**: `kp-issue-new` instructs the user to run `kp-issue-start`
  after planning, and `docs/skill-dependencies.md` documents `kp-issue-start` as
  a dependency of `kp-issue-new`; both read the workflow this issue fixes. Future
  issues that touch the `kp-issue-*` workflow will quote these rule numbers.

## Existing Spec Touchpoints

- **Extends**: none. `docs/specs/skill-dependencies/**` is the specification that
  authored `docs/skill-dependencies.md`, but ASK-7 excludes it as a frozen
  historical record, so this issue is a new boundary rather than an extension.
- **Adjacent**: `docs/specs/issue-planning-recursion/**` (owns the planning
  workflow and its recursion/launch rules), `docs/host-runtime.md` (owns the
  adapter contract that both files cite and that this issue does not change).

## Constraints

- **No skill may be named that cannot be loaded.** Any replacement text must name
  only skills that exist in `skills/` or in a repository declared by
  `config.yaml`.
- **Preserve the document's structure.** Anchors quoted elsewhere
  (`#4-known-gaps`, `#5-troubleshooting`, `#kanpal-mcp-server`) must keep
  resolving; deleting the `spec-driven-development` subsection must not renumber
  sections 4 and 5.
- **Preserve other skills' rows.** Only the `kp-issue-start` row and its §3
  section change; the other 12 matrix rows and the remaining eight Known-gaps
  rows stay byte-identical.
- **Stamp evidence must be real.** The refreshed stamp names the commit and UTC
  date the checks were actually run against, not the commit the change is
  committed in.
- **Markdown only.** No code, no tests, no `config.yaml` edit; `python3 -m
  unittest discover -s tests -p 'test_*.py'` and `skill-manager-cli apply
  --dry-run` must stay green as the regression signal.
