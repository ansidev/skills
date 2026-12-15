# Design Document: retired-spec-dependency-cleanup

## Overview

A two-file, in-place documentation correction. Every `spec-driven-development`
claim is located by section anchor and either deleted or replaced with text that
describes the workflow the repository actually has: specification work happens in
`kp-issue-plan`, and `kp-issue-start` implements the approved result.

There is no runtime component. The design's job is to pin the exact replacement
text so implementation is mechanical and reviewable line-by-line, and to keep the
change from disturbing the structures other documents and tests depend on.

> Template note: `docs/settings/templates/specs/design.md` does not exist in this
> repository (`docs/settings/templates/specs/` ships only `init.json` and
> `requirements-init.md`). This document uses the structure of the existing
> `docs/specs/skill-dependencies/design.md` instead.

## Goals

- Remove every `spec-driven-development` claim from the two live files, keeping
  the historical `docs/specs/**` artifacts untouched.
- Give `kp-issue-start` an implementable specification handoff: find the approved
  spec, verify its approval flags, and stop explicitly when either fails.
- Leave `docs/skill-dependencies.md` internally consistent: no orphaned anchor,
  no surviving cross-reference, every other skill's record byte-identical.

## Non-Goals

- Re-auditing the other 12 skills' dependency rows or the other 8 gap rows.
- Adding a comment-posting obligation beyond the spec pointer and per-task
  progress comments chosen for this spec (Requirement 4).
- Changing `kp-issue-plan`, `kp-issue-finish`, `kp-issue-new`, the Kiro skills,
  `docs/host-runtime.md`, `config.yaml`, or any script.
- Introducing lint, CI, or frontmatter metadata enforcement.

## Boundary Commitments

### This Spec Owns

- The text of `skills/kp-issue-start/SKILL.md` Rules 11 and the Skill selection
  policy lines that name the retired skill, plus Instructions steps 8–10.
- The text of the `kp-issue-start` record in `docs/skill-dependencies.md`: matrix
  row, §3 section, one Known-gaps row, one Known-gaps subsection, one
  troubleshooting entry, one rule citation, and the verification stamp.
- The specification artifacts under `docs/specs/retired-spec-dependency-cleanup/`.

### Out of Boundary

- The workflow semantics of `kp-issue-plan` (already shipped) and of
  `kp-issue-finish` (the knowledge step remains that skill's responsibility).
- Every other row, section, and claim of `docs/skill-dependencies.md`.
- The host-runtime contract and any adapter code.
- Historical specs under `docs/specs/` other than this one.

### Allowed Dependencies

- Read-only: `docs/specs/<feature>/spec.json` approval map, `ls skills/`,
  `config.yaml` install state, `docs/host-runtime.md` for the citations that stay.
- Write: only the two target files and this spec directory.

### Revalidation Triggers

- `kp-issue-plan` changes where it writes specs or drops the `approvals` map →
  Requirement 2's gate is stale.
- `docs/skill-dependencies.md` gains or loses a section, or §4/§5 are renumbered →
  the anchor-stability constraint is stale.
- `kp-issue-start` renumbers its Rules or Instructions → Requirement 7 is stale.
- `tests/test_issue_skills.py` starts asserting on the regions this design edits →
  the confinement rule below is stale.

## Architecture

### Change Surface Map

| File | Region | Operation |
|---|---|---|
| `skills/kp-issue-start/SKILL.md` | Rule 11 (line 25) | replace text |
| | Skill selection policy, always-on bullet (line 50) | replace text |
| | Skill selection policy, `MANDATORY` line (line 65) | replace text |
| | Instructions steps 8–10 (lines 76–94) | replace three steps with three steps, including the `kiro-impl` handoff |
| `docs/skill-dependencies.md` | stamp (line 51) | replace commit and date |
| | matrix row (line 72) | Sibling skills cell → `kiro-impl` (required) |
| | §3 Required list (lines 451–456) | delete one bullet, add the `kiro-impl` bullet |
| | §3 Setup (lines 468–471) | replace all four lines |
| | §3 rule citation (line 464) | `Rule 22` → `Rule 8` |
| | §4 Known-gaps row (line 549) | delete row |
| | §4 subsection (lines 553–566) | delete subsection |
| | §5 troubleshooting (lines 633–647) | remove two mentions |

Nothing else in either file changes — not the surrounding paragraphs, not other
rows, not the remaining §3 bullets, not the heading levels.

### Confinement rule (test safety)

`tests/test_issue_skills.py::test_documented_tui_launch_uses_created_workspace`
extracts the line starting `bash <skill-directory>/lib/host-runtime agent-start`
from `kp-issue-start/SKILL.md` and executes it; other tests assert that adapter
subcommands appear in the skill text. The edit must not touch any
`bash <skill-directory>/lib/host-runtime …` line or the "Managed host automation
workflow" section. All edited regions live above that section.

### Why no diagrams

Two files, thirteen edit sites, no components, no data flow. A diagram would
restate the Change Surface Map.

## Content Contracts

### Rule 11 — replacement

> 11. Completion enforcement (HARD RULE): This skill MUST NOT return until every
> approved task in the specification is implemented, validation is run, a local
> commit is created, and the issue status is changed to `in-review`, in that
> order. Stopping after skill selection, after posting the spec pointer comment,
> after a subset of the approved tasks, before validation, before the commit, or
> before the status change is a violation. The skill drives the FULL workflow:
> assign → worktree gate → skill selection → spec approval verification →
> implementation of the approved tasks → validation → commit → status update.

Trace: Requirement 3.1, 3.2, 3.3, 3.4.

### Skill selection policy — replacement

Always-on bullet:

> - Always-on: project rules (e.g. `AGENTS.md`), coding conventions, and safety rules.

`MANDATORY` line:

> **MANDATORY**: You MUST complete the skill selection policy BEFORE the
> Specification handoff in step 8. Do not skip this step or assume no other
> skills apply.

Trace: Requirement 1.1, 1.2, 1.3.

### Instructions steps 8–10 — replacement

> 8. Specification handoff (HARD RULE): the specification for this issue was
> produced and approved during `kp-issue-plan`. This skill implements it and does
> not repeat requirements, design, or task planning.
>
>    Locate the approved specification under `docs/specs/<feature>/`: the
>    directory whose `spec.json` was created for this issue during planning and
>    whose `approvals.tasks.approved` is `true`. If exactly one directory is
>    unambiguously this issue's specification, use it. If none matches, or more
>    than one could, stop and ask the user which directory to use; never
>    implement without a specification and never guess.
>
>    Read `requirements.md`, `design.md`, and `tasks.md`, then verify `spec.json`
>    reports all three of:
>    - `approvals.requirements.approved` is `true`
>    - `approvals.design.approved` is `true`
>    - `approvals.tasks.approved` is `true`
>
>    If the directory is missing, stop and report the missing path. If any flag is
>    not `true`, stop and report which phase is unapproved. A missing or
>    unapproved specification is an explicit stop, never a silent skip.
>
>    **Implementation handoff**: once those gates pass, this skill starts the
>    implementation by loading the `kiro-impl` skill against the specification
>    directory from this step. `kiro-impl` is what executes the approved tasks;
>    this skill does not re-plan or hand-implement them outside it. If `kiro-impl`
>    cannot be loaded, stop and report it rather than implementing by hand.
>
> 9. Before the first implementation step, post one comment on the issue through
> the `kanpal` MCP tools naming the specification directory from step 8 and the
> approval state you verified. The comment points at the approved specification;
> it does not replace it.
>
> 10. Implement the approved `tasks.md` through the `kiro-impl` skill loaded in
> step 8, following the task order `tasks.md` documents and respecting the
> dependencies each task declares. After each finished task, append a comment to
> the issue through the `kanpal` MCP tools naming that task and its outcome. If a
> task turns out to be wrong or incomplete, report the discrepancy on the issue
> before deviating from the approved specification; do not silently redesign.

Trace: Requirement 2.1–2.7, 4.1–4.4.

Note: step 11 (validation, commit, `in-review`) is unchanged and keeps its number,
so no instruction is renumbered.

### Summary matrix row — replacement

> | `kp-issue-start` | `kanpal` (required) | `kiro-impl` (required) | `bash` (required), `git` (required), `pi` (required) | — none | vendored lib/host-runtime (required) |

Trace: Requirement 5.1.

### §3 `kp-issue-start` — deletions and replacements

- Delete the `spec-driven-development` bullet from Required. The surviving
  Required list is `kanpal`; `git` and `bash`; `pi`, with their existing rationale
  sentences and line wraps unchanged.
- Add one Required bullet for `kiro-impl`, naming Instructions steps 8 and 10 and
  recording that `ansidev/kiro` publishes it under `name: "*"` in `config.yaml`.
- The `kanpal` bullet's step list covers the new step 9–10 comments, so it cites
  Instructions 2, 3–5 and 9–11.
- Setup becomes:

  > Setup: see [Kanpal MCP server](#kanpal-mcp-server) and
  > [Harness-provided tools](#harness-provided-tools) if needed.

- `Rule 22 explicitly states` becomes `Rule 8 explicitly states`.
- The `Host runtime:` paragraph is unchanged.

Trace: Requirement 5.2, 5.3, 5.4, 5.5, 7.1, 7.2.

### §4 Known gaps — deletions

- Delete the table row whose Dependency cell is `spec-driven-development`
  (currently line 549). The table keeps its header and its other 8 rows in place;
  no reordering.
- Delete the subsection `### Dependency with no configured source: `spec-driven-development``
  in full — heading through its final paragraph — together with the blank line
  that separates it from `## 5. Troubleshooting`. Section numbering, and therefore
  the anchors `#4-known-gaps` and `#5-troubleshooting`, are unchanged.
- Both surviving anchor references to that subsection live inside deleted lines
  (`docs/skill-dependencies.md` lines 456 and 647), so nothing else dangles.

Trace: Requirement 6.1, 6.2, 6.4.

### §5 Troubleshooting — `A skill the workflow names cannot be found at all`

- Symptom parenthetical becomes `(`researcher`, `gh-axi`, a `kiro-*` skill)`.
- Resolution keeps the general procedure — add the publishing repository to
  `config.yaml` when missing, then `skill-manager-cli install --repo
  <owner>/<repository> --skill <name>` and `skill-manager-cli apply` — and ends
  there. The trailing sentence naming the retired skill and linking the deleted
  anchor is removed.
- The other five troubleshooting entries are untouched.

Trace: Requirement 6.3, 6.5, 6.6.

### Verification stamp — replacement

> Verified against base commit `f81e268` on 2026-12-15 (UTC) — inventory reproduced with `ls skills/`.

`f81e268` is the commit the re-verification runs against (the branch head before
this change is committed), matching the existing convention where ASK-6's stamp
named `34dce11` while the document landed in `f81e268`.

Trace: Requirement 8.1, 8.2, 8.3.

## File Structure Plan

### Modified

| File | Responsibility after change |
|---|---|
| `skills/kp-issue-start/SKILL.md` | Describes a workflow whose every mandatory step is executable: skill selection, spec approval gate, task-by-task implementation with issue comments, validation, commit, `in-review`. |
| `docs/skill-dependencies.md` | Describes `kp-issue-start`'s real prerequisites (`kanpal`, `bash`, `git`, `pi`, vendored adapter) and no longer records a retired skill anywhere. |

### Created

| File | Responsibility |
|---|---|
| `docs/specs/retired-spec-dependency-cleanup/brief.md` | Discovery record: problem, current state, approach, scope. |
| `docs/specs/retired-spec-dependency-cleanup/requirements.md` | 9 requirements, EARS acceptance criteria. |
| `docs/specs/retired-spec-dependency-cleanup/design.md` | This document: exact replacement contracts. |
| `docs/specs/retired-spec-dependency-cleanup/research.md` | Grounding evidence and decisions. |
| `docs/specs/retired-spec-dependency-cleanup/tasks.md` | Implementation plan. |
| `docs/specs/retired-spec-dependency-cleanup/spec.json` | Phase and approval metadata. |

No file is deleted or moved.

## Testing Strategy

Documentation-only, so verification is grep- and structure-based, plus the
repository's existing suite.

| Check | Command | Expected | Trace |
|---|---|---|---|
| No retired-skill claim in live files | `grep -rn spec-driven-development skills docs/skill-dependencies.md` | no output | 9.1 |
| No retired-skill claim anywhere outside history | `grep -rn spec-driven-development . --exclude-dir=.git` \| filtered to exclude `./docs/specs/` | no output | 9.1 |
| Stale rule citation gone | `grep -n "Rule 22" docs/skill-dependencies.md` | no output | 7.2 |
| Cited rule exists | `grep -c "^8\. " skills/kp-issue-start/SKILL.md` + read Rule 8 | Rule 8 is the worktree rule | 7.1 |
| Matrix row | `grep -n '^| `kp-issue-start`' docs/skill-dependencies.md` | Sibling skills cell is `kiro-impl` (required) | 5.1 |
| §3 prerequisite list | read the `### kp-issue-start` section | only `kanpal`, `kiro-impl`, `git`, `bash`, `pi`, host runtime; no other sibling skill | 5.2, 5.3, 5.4 |
| Gap rows preserved | count table rows in §4 | 8 data rows, identical to the original minus the deleted one | 6.4 |
| Troubleshooting preserved | count `### ` headings in §5 | 6 entries, no `spec-driven-development` mention | 6.5, 6.6 |
| Anchors resolve | `grep -n "](#" docs/skill-dependencies.md` and match each against a heading | every anchor target exists | 6.2 |
| Anchors preserved | `grep -n "^## 4\.\|^## 5\." docs/skill-dependencies.md` | unchanged numbering | 6.2 |
| Confinement | `git diff --name-only` | only the two target files (plus spec dir) | 9.2, 9.3 |
| Adapter lines intact | `grep -c "bash <skill-directory>/lib/host-runtime" skills/kp-issue-start/SKILL.md` before/after | unchanged count | 9.3 |
| Existing suite | `python3 -m unittest discover -s tests -p 'test_*.py'` | all pass | 9.6 |
| Config validity | `skill-manager-cli apply --dry-run` | unchanged plan | 9.6 |
| No new tooling | `git diff --stat` shows no `tests/`, `.github/`, or `config.yaml` change | none | 9.5 |

Manual review items that a grep cannot prove:

- Each rewritten step reads as workflow prose, not as a spec artifact dump.
- Rule 11's completion list and Instructions step 11 agree on the same ending
  (validation → commit → `in-review`).
- Every sentence this change introduces is traceable to the planning workflow or
  to a file/command in this repository; no claim about a skill, repository, or
  tool that no source names (Requirement 9.4).
- The §3 `kp-issue-start` section still explains *why* each surviving dependency
  is needed, in the document's existing voice.
