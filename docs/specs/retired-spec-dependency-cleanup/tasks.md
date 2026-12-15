# Implementation Plan: retired-spec-dependency-cleanup

## Overview

Remove every live `spec-driven-development` claim from `skills/kp-issue-start/SKILL.md` and `docs/skill-dependencies.md`, replacing the start workflow's specification phase with the handoff that planning already produces. Documentation only: no script, `config.yaml`, `docs/host-runtime.md`, or other skill changes, and no new tooling.

Ordering matters in two ways. The workflow contract is rewritten first so the reference document describes something that already exists. The stamp is refreshed last, after every claim it attests is in its final form. Tasks 1–3 touch the same files sequentially and are not `(P)`; no task rewrites content another task owns.

Spec: `docs/specs/retired-spec-dependency-cleanup/` — `requirements.md`, `design.md`, `research.md`, `brief.md`.

## Tasks

- [x] 1. Rewrite the start workflow contract against the spec approved in planning
- [x] 1.1 Replace the completion rule
  - Rule 11 requires every approved task in the specification to be implemented, validation to be run, a local commit to be created, and the issue status to be changed to `in-review`, in that order.
  - The rule names the new workflow as assign → worktree gate → skill selection → spec approval verification → implementation of the approved tasks → validation → commit → status update, and cites no phase of any skill.
  - The stop conditions become: after skill selection, after the spec pointer comment, after a subset of the approved tasks, before validation, before the commit, or before the status change.
  - The existing prohibitions survive untouched: never set the issue to `done`, never push, never stage unrelated files or temp artifacts.
  - _Boundary: skills/kp-issue-start/SKILL.md (Rule 11)_
  - Observable completion: Rule 11 contains no `spec-driven-development` text, no "phase" reference, and its completion list ends at the status change.
  - _Requirements: 1.1, 3.1, 3.2, 3.3, 3.4_

- [x] 1.2 Remove the retired skill from the skill selection policy
  - The always-on bullet names project rules (`AGENTS.md`), coding conventions, and safety rules, and nothing that cannot be loaded from `skills/` or a declared repository.
  - The `MANDATORY` line points at the specification handoff inside the skill ("BEFORE the Specification handoff in step 8") instead of at the retired skill, and keeps its "do not skip" force.
  - The rest of the policy — the four selection stages, the seven execution bullets, the "prefer the smallest sufficient set" rule — is byte-identical.
  - _Boundary: skills/kp-issue-start/SKILL.md (Skill selection policy)_
  - Observable completion: both edited lines name only loadable skills or in-skill steps, and the policy's remaining lines are unchanged.
  - _Requirements: 1.2, 1.3_

- [x] 1.3 Replace Instructions steps 8–10 with the specification handoff, the spec pointer, and task-by-task implementation
  - Step 8 locates the approved specification under `docs/specs/<feature>/`, defined as the directory created for this issue during planning whose `spec.json` reports `approvals.tasks.approved` true, and requires reading `requirements.md`, `design.md`, and `tasks.md`.
  - Step 8 makes the mapping ambiguity an explicit stop: when no directory matches, or more than one could, stop and ask the user which directory to use — never guess, never implement without a specification.
  - Step 8 makes approval a gate: if the directory is missing, stop and report the missing path; if any of `approvals.requirements.approved`, `approvals.design.approved`, or `approvals.tasks.approved` is not true, stop and report which phase is unapproved. A missing or unapproved spec is an explicit stop, never a silent skip.
  - Step 9 posts one comment through the `kanpal` MCP tools before the first implementation step, naming the spec directory and the approval state verified in step 8, and states that the comment points at the specification rather than replacing it.
  - Step 10 implements the approved `tasks.md` in its documented order respecting declared dependencies, appends a `kanpal` comment naming each finished task and its outcome, and requires reporting a wrong or incomplete task on the issue before deviating — no silent redesign.
  - Step 11 (validation, commit, `in-review`) keeps its number and text; no instruction is renumbered.
  - No `bash <skill-directory>/lib/host-runtime …` line and no part of the "Managed host automation workflow" section is touched, because `tests/test_issue_skills.py` extracts and executes those lines.
  - _Boundary: skills/kp-issue-start/SKILL.md (Instructions steps 8–11)_
  - Observable completion: the three new steps exist with their stop conditions, the runtime command lines still extract unchanged, and the Instructions list still runs 1 through 11.
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 4.1, 4.2, 4.3, 4.4_

- [x] 1.4 Hand the implementation itself to `kiro-impl`
  - Step 8 ends with an implementation handoff paragraph: once the approval gates pass, this skill starts the implementation by loading `kiro-impl` against the specification directory, and stops to report rather than implementing by hand when `kiro-impl` cannot be loaded.
  - Step 10 implements the approved `tasks.md` through the `kiro-impl` skill loaded in step 8 rather than describing implementation in the abstract.
  - No other step changes, so numbering and the step 11 validation/commit/status sequence stay intact.
  - _Boundary: skills/kp-issue-start/SKILL.md (Instructions steps 8 and 10)_
  - Observable completion: both steps name `kiro-impl`, the handoff paragraph sits inside step 8 after the approval gate, and no by-hand implementation path remains in the skill.
  - _Requirements: 2.7_

- [x] 2. Correct the `kp-issue-start` record in the dependency reference
- [x] 2.1 Fix the summary matrix row
  - The Sibling skills cell becomes `kiro-impl` (required) — the skill the workflow loads — not the empty `— none` a skill with no siblings would show.
  - The other four cells keep their current content: `kanpal` (required); `bash`, `git`, `pi` (each required); `— none` env vars; vendored `lib/host-runtime` (required).
  - No other row of the 13-row matrix changes, and the table keeps its column order.
  - _Boundary: docs/skill-dependencies.md (§1 Summary matrix)_
  - Observable completion: the row shows `kiro-impl` (required) for siblings, all five columns are non-blank, and no other row differs from its previous text.
  - _Requirements: 5.1_

- [x] 2.2 Rewrite the per-skill section for `kp-issue-start`
  - Delete the `spec-driven-development` bullet from Required, leaving `kanpal`, `git` and `bash`, and `pi` with their existing rationale sentences and wrapping, then add one Required bullet for `kiro-impl` naming Instructions steps 8 and 10 and recording that `ansidev/kiro` publishes it in `config.yaml`.
  - The `kanpal` bullet's step list covers the new step 9–10 comments, so it cites Instructions 2, 3–5 and 9–11.
  - Setup becomes a pointer to the Kanpal MCP server and harness-provided tools sections only — no instruction to declare a publishing repository, install, or apply a retired skill.
  - The stale rule citation becomes `Rule 8`, which is the worktree enforcement rule the sentence describes.
  - The `Host runtime:` paragraph keeps its operations, stop conditions, and `docs/host-runtime.md` link unchanged.
  - _Boundary: docs/skill-dependencies.md (§3 kp-issue-start)_
  - Observable completion: the section names `kiro-impl` as its only sibling skill, its setup sentence contains no install instruction for a retired skill, and its rule citation resolves to Rule 8 in the edited skill.
  - _Requirements: 5.2, 5.3, 5.4, 5.5, 7.1, 7.2_

- [x] 3. Remove the retired-dependency claims from the gap and troubleshooting records
- [x] 3.1 Rewrite the troubleshooting entry for a skill that cannot be found
  - The symptom parenthetical lists the surviving examples — `researcher`, `gh-axi`, a `kiro-*` skill — and drops the retired skill.
  - The resolution keeps the general procedure (add the publishing repository to `config.yaml` when missing, then `skill-manager-cli install --repo <owner>/<repository> --skill <name>` and `skill-manager-cli apply`) and ends there; the trailing sentence naming the retired skill and the deleted anchor is gone.
  - The other five troubleshooting entries keep their headings, symptom, cause, and resolution unchanged.
  - This runs before 3.2 on purpose: it removes the §5 reference to the Known-gaps subsection (line 647) before that subsection is deleted, so no internal anchor is ever left dangling between the two tasks.
  - _Boundary: docs/skill-dependencies.md (§5 Troubleshooting)_
  - Observable completion: the entry names no retired skill, still states symptom → cause → resolution, and the section still has 6 entries.
  - _Requirements: 6.3, 6.5, 6.6_

- [x] 3.2 Delete the Known-gaps row and its dedicated subsection
  - Remove the table row whose Dependency cell is `spec-driven-development`; the table keeps its header and its other 8 rows in their current order.
  - Remove the whole `### Dependency with no configured source: spec-driven-development` subsection, heading through final paragraph, plus the blank line that separates it from the next section, so no double blank line remains.
  - Sections keep their numbering: `## 4. Known gaps` and `## 5. Troubleshooting` are unchanged, so the anchors `#4-known-gaps` and `#5-troubleshooting` still resolve.
  - By this point both cross-references to the deleted subsection are gone — the §3 one inside the bullet deleted in 2.2, the §5 one in 3.1 — so no `](#…)` link is left dangling.
  - _Boundary: docs/skill-dependencies.md (§4 Known gaps)_
  - Observable completion: the table has 8 data rows and no retired dependency, the subsection is absent, and a scan of every `](#…)` anchor in the file finds a matching heading.
  - _Requirements: 6.1, 6.2, 6.4_

- [x] 4. Re-verify the document and prove the change is confined to documentation
- [x] 4.1 Re-run the document's own maintenance checklist and refresh the stamp
  - Re-run the checks its Maintenance section names: the 13 headings and 13 matrix rows against `ls skills/`, every documented identifier against its `SKILL.md`, every `state:` claim against `config.yaml`, and both `README.md` / `AGENTS.md` links against their targets.
  - Re-record the findings for the edited claims and stop if any check contradicts the text rather than editing around it.
  - Stamp the result exactly in the existing form — `Verified against base commit <short-sha> on <UTC-date> — inventory reproduced with ls skills/` — naming the commit the checks ran against (`f81e268`) as the existing convention does, not the commit this change lands in.
  - Keep the surrounding inventory statement and its `ls skills/` claim intact, including the "thirteen skill directories plus `lib/`, which is not a skill" statement that the 13-row and 13-heading checks depend on.
  - _Boundary: docs/skill-dependencies.md (stamp and Maintenance claims)_
  - Observable completion: the stamp names the verified commit and a date no earlier than the verification, the inventory statement still yields thirteen skill directories plus `lib/`, and every checklist item has a recorded outcome.
  - _Requirements: 8.1, 8.2, 8.3_

- [x] 4.2 Run the acceptance checks and the existing suite
  - `grep -rn spec-driven-development skills docs/skill-dependencies.md` returns nothing, and the same search over the repository excluding `.git/` and `docs/specs/` returns nothing.
  - `grep -n "Rule 22" docs/skill-dependencies.md` returns nothing, and every cited `kp-issue-start` rule number exists in the edited skill.
  - Structure checks: 13 matrix rows, 8 Known-gaps data rows, 6 troubleshooting entries, unchanged `## 4.` / `## 5.` numbering, every internal anchor resolving.
  - Confinement checks: `git diff --name-only` shows only `skills/kp-issue-start/SKILL.md` and `docs/skill-dependencies.md`; the count of `bash <skill-directory>/lib/host-runtime` lines in the skill equals the baseline taken from `git show HEAD:skills/kp-issue-start/SKILL.md`; and no `tests/`, `.github/`, or `config.yaml` change appears.
  - Regression checks: `python3 -m unittest discover -s tests -p 'test_*.py'` passes, and `skill-manager-cli apply --dry-run` produces a plan identical to the pre-change plan — no configured repository, skill file, or `state:` value this plan reads is touched, so any differing entry is a failure.
  - Traceability check (manual, no grep can prove it): every sentence the change introduces cites the planning workflow, a file, or a command in this repository, and no claim about a skill, repository, or tool that no source names survives.
  - Record the evidence for each check in the completion report; a failing check stops the run rather than being narrated away.
  - _Boundary: verification of both edited files_
  - Observable completion: every check above has a recorded command and result, and the suite plus dry-run plans are green on the final file state.
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 7.2_

## Notes

- No task is marked `(P)`: tasks 1, 2, and 3 all edit the two target files, and the stamp must follow the edits it attests.
- Task 4.2 is the gate for the issue's acceptance criteria; if it fails, the correct outcome is a stopped run with the failing command and output, not an adjusted claim.
- Historical `docs/specs/**` artifacts are never edited, including the `skill-dependencies` spec that authored the reference document.
