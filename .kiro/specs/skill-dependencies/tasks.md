# Implementation Plan: skill-dependencies

## Overview

Deliver `docs/skill-dependencies.md` — one prerequisite reference covering all 13 local skills — plus a link from `README.md` (`## Manage skills`) and `AGENTS.md` (`## Layout`). Documentation only: nothing under `skills/` changes, `config.yaml` is not edited, no automation is added.

All content tasks append to the same single file. Ordering is enforced rather than file locking: tasks run in sequence, each owns named sections, and no task rewrites or reorders content another task owns. No content task is marked `(P)`; only the two link edits on separate files are.

Spec: `.kiro/specs/skill-dependencies/` — `requirements.md`, `design.md`, `research.md`, `brief.md`.

## Tasks

- [x] 1. Create the reference document shell
  - Header stating the document's purpose, scope, and the one-hop path from `README.md` / `AGENTS.md`, then a short reading-order index (matrix → shared prerequisites → per-skill → gaps → troubleshooting).
  - Closed legend, exhaustive and no other forms: `name (required)`, `name (optional)`, `— none`, plus the Host runtime column's two fixed forms `vendored lib/host-runtime (required)` and `described in prose (required)`.
  - Stamp line, exactly: `Verified against base commit <short-sha> on <YYYY-MM-DD> (UTC) — inventory reproduced with ls skills/.`
  - Inventory statement: `ls skills/` yields 13 skill directories plus `lib/`; `lib/` is the shared adapter source, is not a skill, and receives no matrix row and no heading; any skill named by a claim but missing from `skills/` is published as `absent from skills/` and its claim marked unverifiable.
  - _Boundary: docs/skill-dependencies.md (header, legend, stamp, inventory)_
  - Observable completion: the file exists with the purpose paragraph, the legend naming all five forms, the stamp line, and the inventory statement.
  - _Requirements: 1.1, 2.1, 2.2, 2.3, 3.4_

- [x] 2. Populate the 13-row summary matrix
  - One row per skill directory under `§1`, column order: MCP servers & tools, sibling skills, CLI tools, env vars, host runtime; rows ordered as the directories appear in `ls skills/`.
  - Cells are identifier-only — names with their required/optional marker, or `— none`. Adapter operations, stop conditions, and inheritance notes belong to `§3`, so a cell carries nothing but a name and its marker; `kp-issue-finish` uses the fixed `vendored lib/host-runtime (required)` form and its second vendored script is named only in its `§3` paragraph.
  - No blank cells; a dependency reached only through another skill shows `— none` here and its inheritance is stated in `§3`.
  - _Boundary: docs/skill-dependencies.md (§1 Summary matrix)_
  - Observable completion: 13 rows whose skill names match `ls skills/` exactly, five populated non-blank dependency columns per row, and no cell containing prose beyond a name and marker.
  - _Requirements: 2.1, 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 3. Document shared prerequisites and one-time installation
- [x] 3.1 Installer, dependency repositories, and configuration semantics
  - `skill-manager-cli` itself as the prerequisite of every quoted install command, then only the repositories a local skill consumes (`obra/superpowers`, `ansidev/kiro`, `krzysztofdudek/ResearcherSkill`, `kunchenguid/gh-axi`, `./`), the `state` default, and the exact `apply` / `install` / `uninstall` syntax as documented in `README.md`.
  - _Boundary: docs/skill-dependencies.md (§2 "The installer" and "Dependency repositories" sub-headings)_
  - Observable completion: every quoted command names its prerequisite, every repository that supplies a local-skill dependency is listed, and no syntax appears that `README.md` does not document.
  - _Requirements: 4.3, 5.3_
- [x] 3.2 External MCP servers and harness-provided tools
  - Kanpal: registration lives in the agent's MCP configuration (this environment: `~/.pi/agent/mcp.json`), token via `KANPAL_MCP_TOKEN`, verified by invoking a read-only tool rather than by an invented config snippet; the text states the repository supplies neither the file nor the variable.
  - `kb-okf`: registration plus the required absolute working directory, the Open Knowledge checkout the skill assumes (`/Users/ansidev/projects/kb`), and that the checkout must contain `.ok/config.yml`.
  - Harness-provided `ask_user_question`, needed by `kp-issue-new`, `kp-issue-plan`, and `kp-project-new`, marked as supplied by the agent harness and not by this repository or any declared marketplace.
  - _Boundary: docs/skill-dependencies.md (§2 "Kanpal MCP", "kb-okf MCP", "Harness-provided tools" sub-headings)_
  - Observable completion: each entry states where it is configured, what proves it works, and what the repository cannot supply.
  - _Requirements: 5.1, 5.2_
- [x] 3.3 Host runtime pointer and shared binaries
  - One paragraph plus a link to `docs/host-runtime.md` covering the adapter contract, the runtime ids, and that an unresolved runtime is a stop condition for the `kp-issue-*` skills — with no detection table, no envelope, no capabilities matrix, and no operation-to-command mappings.
  - One-time binaries (`git`, `python3`, `zoxide`), each naming the skill that hard-requires it, so no per-skill section has to restate a binary install.
  - _Boundary: docs/skill-dependencies.md (§2 "Host runtime" and "Shared binaries" sub-headings)_
  - Observable completion: host-runtime content appears only as pointer plus stop condition, and each shared binary is stated once with its requiring skill.
  - _Requirements: 5.4, 5.5_

- [x] 4. Author the per-skill reference
- [x] 4.1 Sections for `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr`
  - Each section: one-line purpose, required dependencies, optional dependencies, a pointer to `§2` instead of repeated setup steps, the failure-step rationale for every dependency (the step or rule that cannot run and the consequence, per the design's rationale contract), and a host-runtime line reading `none / no vendored adapter` where true.
  - `ad-review-pr` states the optional `gh-axi` GitHub path and the `git`-only fallback explicitly.
  - _Boundary: docs/skill-dependencies.md (§3, ad-* sections)_
  - Observable completion: four headings named exactly after their directories, each separating required from optional and stating a failing step per dependency.
  - _Requirements: 1.5, 4.1, 4.2, 4.4, 4.5, 4.6, 5.6_
- [x] 4.2 Section for `add-knowledge`
  - kb-okf tools it drives (`search`, `ok_skills`, `ok_exec`, the write/edit/move tools, `lint`, `audit`), the required absolute working directory, the Open Knowledge checkout expectation, the `open-knowledge` validation gate, and the failure rationale when the MCP server or `cwd` is absent.
  - _Boundary: docs/skill-dependencies.md (§3, add-knowledge section)_
  - Observable completion: one heading naming every kb-okf tool from the design contract and calling out the working-directory prerequisite.
  - _Requirements: 1.5, 4.1, 4.2, 4.3, 4.4, 4.5, 5.6_
- [x] 4.3 Sections for `agent-read-session`, `wt-commit`, `wt-rebase`
  - `agent-read-session`: both parsers, the `pi` session store under `~/.pi/agent/sessions/`, and the `opencode` CLI with `session export`, with the degraded path when one agent CLI is unavailable.
  - `wt-commit` and `wt-rebase`: `git` only, plus `wt-rebase`'s inline `GIT_EDITOR` for non-interactive continuation; both host-runtime lines read `none / no vendored adapter`.
  - _Boundary: docs/skill-dependencies.md (§3, utility sections)_
  - Observable completion: three headings named exactly after their directories, each naming its binaries and the degradation when one is absent.
  - _Requirements: 1.5, 4.1, 4.2, 4.4, 4.5, 5.6_
- [x] 4.4 Sections for the five `kp-*` skills
  - Each names its kanpal tools, sibling skills, and CLIs, then a host-runtime paragraph: whether the adapter is vendored or only described in prose, the operations it calls, the `unknown` stop condition, the `outside` behavior, and for `kp-issue-finish` the extra vendored `lib/workspace-id-for-path.sh`; the contract itself is linked, never restated.
  - `kp-issue-plan` records `zoxide` as required through its import script and `pi` as required for the desktop launch path; `kp-issue-start` records `spec-driven-development` as required and always-on.
  - _Boundary: docs/skill-dependencies.md (§3, kp-* sections)_
  - Observable completion: five headings named exactly after their directories, each naming adapter operations and stop conditions and linking out for contract detail.
  - _Requirements: 1.5, 4.1, 4.2, 4.3, 4.4, 4.5, 5.6_

- [x] 5. Report known gaps
  - Preamble stating these are findings, reported and not fixed, then the five classes: required dependency installed as `uninstalled` (`dispatching-parallel-agents`, `using-git-worktrees`, `requesting-code-review`, `finishing-a-development-branch` for `ad-implement`; `systematic-debugging` for `ad-investigate`); optional dependency unavailable as configured (`gh-axi`); required dependency declared in no repository (`spec-driven-development`, with its three-step add-repository / install / `apply --dry-run` template and the explicit statement that the owner/repository cannot be derived from repository evidence); local skill itself `uninstalled` (the four `ad-*` skills, nine of thirteen installed); and the observed defect left unfixed (`ad-review-pr` pointing at `skills/ad-review-output-format.md`, which sits at the repository root).
  - Each row names the requiring skill, the observed `config.yaml` state, the consequence, and the action that clears it.
  - _Boundary: docs/skill-dependencies.md (§4 Known gaps)_
  - Observable completion: every gap row carries a resolving action, `spec-driven-development` is not given a fabricated owner/repository, and the section states the gaps are not being fixed here.
  - _Requirements: 4.3, 6.1, 6.2, 6.3, 6.4_

- [x] 6. Add troubleshooting and maintenance sections
- [x] 6.1 Six troubleshooting entries
  - Invalid or revoked `KANPAL_MCP_TOKEN`; a kb-okf call without a working directory; a missing vendored `lib/host-runtime`; an unresolved runtime while inside a managed terminal UI; a missing `zoxide` at the import step; a skill absent from every configured repository.
  - Every entry states Symptom → Cause → Resolution in that order; for the runtime entry the cause links to `docs/host-runtime.md` → Runtime detection instead of re-deriving probes or error codes.
  - _Boundary: docs/skill-dependencies.md (§5 Troubleshooting)_
  - Observable completion: every entry carries all three parts, and a reader can map an observed failure to exactly one entry and one resolution.
  - _Requirements: 5.5, 7.1, 7.2, 7.3, 7.4, 7.5_
- [x] 6.2 Maintenance section
  - Revalidation triggers (skill added/renamed/removed, a `SKILL.md` gaining or losing a dependency, a `config.yaml` state or repository change, a `docs/host-runtime.md` contract change, restructured entry points) and the command that reproduces the inventory.
  - _Boundary: docs/skill-dependencies.md (§6 Maintenance)_
  - Observable completion: the section states what invalidates the stamp and how to renew it, and adds no script or workflow.
  - _Requirements: 2.2, 8.4_

- [x] 7. Link from repository entry points
- [x] 7.1 (P) Add the README link
  - One short `### Skill dependencies` subsection at the end of `## Manage skills`, after the `install` / `uninstall` command block and before `## Skill desired state`: one sentence plus a relative link to `docs/skill-dependencies.md`.
  - _Boundary: README.md_
  - _Depends: 1_
  - Observable completion: `grep -n skill-dependencies README.md` finds exactly one reference, it sits inside `## Manage skills`, and the diff contains only added lines.
  - _Requirements: 1.2, 1.4, 8.5_
- [x] 7.2 (P) Add the AGENTS link
  - Extend the existing `docs/` layout bullet or add one `## Layout` bullet linking the document, keeping the `docs/host-runtime.md` reference intact.
  - _Boundary: AGENTS.md_
  - _Depends: 1_
  - Observable completion: `grep -n skill-dependencies AGENTS.md` finds exactly one reference and the host-runtime bullet still reads correctly.
  - _Requirements: 1.3, 1.4, 8.5_

- [x] 8. Verify the document against its sources
- [x] 8.1 Identifier and state verification sweep
  - Check every MCP tool, sibling skill, CLI binary, and env var named in the document against the corresponding `skills/<skill>/SKILL.md`, and every `state:` claim against `config.yaml`; correct identifiers and state claims in place, within the section or sub-heading that owns them.
  - _Boundary: docs/skill-dependencies.md (verification pass; identifier and state corrections only)_
  - _Depends: 5, 6.2_
  - Observable completion: every dependency claim traces to a source occurrence, with no documented identifier lacking one and no `state:` claim disagreeing with `config.yaml`.
  - _Requirements: 8.1, 8.2_
- [x] 8.2 Scope and link verification
  - `git status --porcelain skills/ config.yaml` is empty; `python3 -m unittest discover -s tests -p 'test_*.py'` still passes unchanged; both links resolve from the repository root; the stamp's sha equals the authoring-time `git rev-parse --short HEAD` (the base commit, which does not contain the document) and its date equals the authoring date in UTC.
  - _Depends: 7.1, 7.2, 8.1_
  - Observable completion: the working tree contains only the new document, the two link edits, and this spec directory, and the test suite result is unchanged.
  - _Requirements: 1.2, 1.3, 1.4, 4.6, 8.3, 8.4, 8.5_

## Notes

- Design's code-only-focus rule excludes documentation tasks by default; for this spec the document *is* the deliverable, and the requirements and design gate that explicitly (Requirement 8.4 adds no automation, Non-Goals exclude generators).
- Tasks 1–6 append to one file in ascending order; a later task may add prose inside a section it owns but never reorders or rewrites an earlier task's section.
- Verification is inspection plus diff discipline by design (no script, no CI, no lint rule), so task 8 produces evidence rather than automation.
