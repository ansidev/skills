# Research & Design Decisions: retired-spec-dependency-cleanup

## Summary

Retirement verification: `config.yaml` declares no repository publishing
`spec-driven-development` and no entry for it; neither `~/.agents/skills` nor
`~/.pi/agent/skills` contains it. A repository-wide search excluding `docs/specs/`
finds 18 lines in exactly two files. The change is a documentation correction
whose only non-trivial decision is what replaces the deleted specification
workflow in `kp-issue-start` Instructions steps 8–10.

Discovery type: **minimal**. The affected surface is two Markdown files that were
read in full during discovery; no external dependency, API, or library is
involved, so no sub-agent research or web lookup was warranted.

## Research Log

### Claim sites and their exact anchors

Investigated: `grep -rn spec-driven-development . --exclude-dir=.git` plus a full
read of both files.

Findings:

- `skills/kp-issue-start/SKILL.md` — 6 sites: Rule 11 (line 25), Skill selection
  policy always-on bullet (line 50), the `MANDATORY` line (line 65), Instructions
  step 8 (lines 76–83), step 9 (line 85), step 10 (lines 87–94).
- `docs/skill-dependencies.md` — 12 lines in 7 places: stamp (51), matrix row
  (72), §3 Required bullet (451–456), §3 Setup (468–471), §3 stale rule citation
  (464), Known-gaps row (549), subsection (553–566), troubleshooting (633–647).

Implication: the two files fail in different ways. `kp-issue-start` states an
unexecutable obligation; the reference document states an unsatisfiable
prerequisite and repeats it in four places, so removal must hit all four or the
document contradicts itself.

Source: `skills/kp-issue-start/SKILL.md`, `docs/skill-dependencies.md`.

### Planning workflow output layout and approval map

Investigated: `docs/specs/skill-dependencies/spec.json`,
`docs/settings/templates/specs/init.json`, `kiro-spec-*` skill instructions.

Findings:

- A spec lives at `docs/specs/<feature>/` with `brief.md`, `spec.json`,
  `requirements.md`, `design.md`, `research.md`, `tasks.md`.
- `spec.json` carries `phase` and an `approvals` map with
  `{generated, approved}` per phase.
- `kp-issue-plan` writes these and gates the `todo` transition on user approval;
  it does not record the issue key inside the spec artifacts.

Implication: "implement the approved spec" is verifiable (`approvals.*.approved`)
but the issue → feature-directory mapping is not recorded anywhere, so the
rewritten step must require the agent to stop and ask when the mapping is not
unambiguous.

Source: `docs/specs/skill-dependencies/spec.json`,
`docs/settings/templates/specs/init.json`.

### Existing test coupling to `kp-issue-start`

Investigated: `tests/test_issue_skills.py`.

Findings: `test_documented_tui_launch_uses_created_workspace` extracts the line
beginning `bash <skill-directory>/lib/host-runtime agent-start` out of the skill
and executes it. Several other tests assert adapter subcommands appear in the
skill text.

Implication: the adapter invocation lines and the Managed host automation
workflow section are load-bearing for the test suite; the edit must confine itself
to Rule 11, the two skill-selection lines, and Instructions steps 8–10.

Source: `tests/test_issue_skills.py`.

### Repository conventions for spec documents

Investigated: `docs/specs/skill-dependencies/{design,research,tasks}.md`,
`docs/specs/issue-planning-recursion/`.

Findings: `docs/settings/templates/specs/` ships only `init.json` and
`requirements-init.md`; there is no `design.md`, `research.md`, or `tasks.md`
template. The two existing specs therefore define the de-facto structure:
Overview / Goals / Non-Goals / Boundary Commitments / Architecture / Content
Contracts / File Structure Plan / Testing Strategy.

Implication: use the existing-spec structure with a fallback-structure note rather
than inventing a new shape.

Source: `docs/specs/skill-dependencies/design.md`, `docs/settings/templates/specs/`.

### Gap-row and troubleshooting inventory

Investigated: `docs/skill-dependencies.md` §§4–5.

Findings: the Known-gaps table has 9 data rows. Deleting row 549 leaves 8: five
Superpowers requirements, `gh-axi`, the four uninstalled local skills, and the
`ad-review-pr` output-format defect. Troubleshooting has 6 entries, one of which
names the retired skill twice.

Implication: the deletion is surgical; no renumbering, no anchor renames, and
sections 4 and 5 keep their numbering so cross-document anchors
(`#4-known-gaps`, `#5-troubleshooting`) still resolve.

Source: `docs/skill-dependencies.md` §§4–5.

## Architecture Pattern Evaluation

Not applicable in the architectural sense — this is a two-file documentation
correction with no runtime component. The pattern that matters is *in-place
surgical rewrite*: locate each claim by its section anchor, replace or delete it
in place, leave the surrounding structure and every other skill's record
untouched. Chosen over a restructure because the reference document is quoted by
section anchor and rule number from other documents and specs.

## Design Decisions

### Decision: Replace three instruction steps with three different steps

Chosen: keep steps 8, 9, and 10 as steps 8, 9, and 10, but repurpose them as
spec-approval verification, spec-pointer comment, and task-by-task implementation
with progress comments. Rule 11 and step 11 (validation, commit, `in-review`)
keep their numbers.

Rejected: collapsing to two steps and renumbering. The reference document and the
issue both cite step numbers, and renumbering widens the diff for no benefit.

### Decision: The spec gate is `spec.json` approvals, not prose

Chosen: the rewritten step requires all three `approvals.*.approved` flags to be
`true`, and stops naming the unapproved phase otherwise.

Rejected: "read the approved spec and implement it" without a gate. That is the
ambiguity the issue is fixing: an agent could claim approval it never checked.

### Decision: Ambiguous spec-to-issue mapping stops and asks

Chosen: when the `docs/specs/` directory cannot be unambiguously matched to the
issue, the agent stops and asks the user.

Rejected: guessing the most recently modified spec directory. Wrong-spec
implementation is worse than a stop, and the repository records no issue key in
the spec artifacts.

### Decision: Issue comments carry a spec pointer and a per-task log

Chosen (user decision, Option C): before implementing, one comment naming the
spec directory and the verified approval state; after each finished task, one
progress comment naming the task and its outcome. Both go through the existing
`kanpal` MCP dependency.

Rejected: dropping the comment step (loses the issue-visible record the old
step 9 provided) and keeping it as a phase-1 artifact dump (there is no phase 1).

### Decision: Stamp names the base commit, not the change commit

Chosen: `Verified against base commit \`f81e268\` on 2026-12-15 (UTC)`, matching
the existing convention where ASK-6's stamp named `34dce11` while the document
landed in `f81e268`.

Rejected: stamping the commit the change lands in. That value is unknown until
after the commit exists, and the document's own Maintenance section defines the
stamp as the state the claims were checked against.

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| A second unapproved spec directory exists, so the agent implements the wrong one | Step 8 requires stopping and asking when the mapping is not unambiguous |
| Deleting the Known-gaps row leaves an anchor referenced elsewhere | Grep every `#dependency-with-no-configured-source` reference in the repository before finalizing |
| The edit disturbs adapter lines that tests execute | Confine the diff to the three named regions; run the suite |
| Stamp claims a verification that was not performed | Re-run the document's own Maintenance checklist before writing the stamp |
| The rewritten workflow loses the "never silently skip" guarantee | Requirements 2.3 and 2.4 are the acceptance tests for that guarantee |

## References

- `skills/kp-issue-start/SKILL.md`
- `docs/skill-dependencies.md`
- `docs/specs/skill-dependencies/spec.json` (approval-map precedent)
- `docs/settings/templates/specs/init.json`
- `tests/test_issue_skills.py`
- `docs/host-runtime.md` (unchanged contract)
