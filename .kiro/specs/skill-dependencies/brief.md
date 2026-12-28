# Brief: skill-dependencies

## Problem

The 13 local skills in `skills/` describe their workflows but never state what must already exist before the workflow can run. A user invoking `kp-issue-plan` without the Kanpal MCP server, or `ad-research` without the `researcher` and `add-knowledge` skills, only finds out when the first tool call fails mid-workflow. The dependency knowledge exists today only as implicit knowledge inside each `SKILL.md` and as `state:` entries in `config.yaml`, and no reader can consult either as a prerequisite checklist.

## Current State

- `README.md` documents only how to run `skill-manager-cli` (`apply`, `--dry-run`, `--yes`, `install`, `uninstall`) and the `state:` field of `config.yaml` (lines 5–37 and 39–57).
- `AGENTS.md` documents layout and commands, and already points at `docs/host-runtime.md` for the shared adapter (line 10).
- `docs/host-runtime.md` (201 lines) owns the host-runtime contract: detection order, envelope shape, operation/command mappings, capabilities matrix, error codes, and the `unknown` → `DETECT_FAILED` stop condition.
- No file in the repository documents which MCP servers a skill calls, which sibling skills it requires, which CLIs it shells out to, or which environment variables it reads. MCP configuration content (`~/.pi/agent/mcp.json`, `KANPAL_MCP_TOKEN`, `kb-okf` registration) appears nowhere in the repository.
- `config.yaml` marks `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr` as `uninstalled`, and of the Superpowers skills `ad-implement` depends on, only `test-driven-development` and `verification-before-completion` are `installed`; `dispatching-parallel-agents`, `using-git-worktrees`, `requesting-code-review` and `finishing-a-development-branch` are `uninstalled`. `gh-axi` is `uninstalled` too.

## Desired Outcome

A single reference document, `docs/skill-dependencies.md`, that lets a user answer "can I run this skill yet?" before invoking it: a summary matrix for scanning all 13 skills, per-skill sections with the concrete dependency list and the exact setup action, the shared prerequisites that several skills rely on, an explicit known-gaps section covering the `config.yaml` install-state mismatches, and troubleshooting for the failure messages a user actually hits. Linked from `README.md` and `AGENTS.md` so it is discoverable from the two entry points a new user reads first.

## Approach

Chosen: single reference doc (approach A from discovery) — one `docs/skill-dependencies.md` holding summary matrix, per-skill sections, shared prerequisites, known gaps, and troubleshooting, in that reading order. A "Last verified" line names the commit and date on which the matrix was checked against `skills/**/SKILL.md` and `config.yaml`, so drift is visible to a reader without adding a lint or CI check.

Rejected: splitting the shared setup content into a second document (`docs/setup.md`). It introduces a cross-document convention the issue did not ask for and splits one question — "what do I need?" — across two files.

Rejected (by explicit non-goal): a generated or validated dependency matrix, e.g. a script or test that greps `SKILL.md` files and asserts coverage. The issue rules out strict validation, lint tests, and frontmatter metadata requirements.

## Scope

- **In**: `docs/skill-dependencies.md` with summary matrix, per-skill sections for all 13 skills, shared setup prerequisites, known gaps, troubleshooting; linking from `README.md` and `AGENTS.md`.
- **Out**: any edit under `skills/` (including `SKILL.md`, scripts, and vendored `lib/host-runtime*`); changes to `config.yaml` install state; lint, CI, or validation tooling; changes to skill behavior; restating the host-runtime contract.

## Boundary Candidates

- Prerequisite inventory per skill: MCP servers and their tool names, sibling skills, CLI binaries, environment variables, host-runtime dependency, marked required or optional.
- Shared setup surface: Kanpal MCP, `kb-okf` MCP, the declared skill repositories in `config.yaml`, host-runtime contract.
- Install-state reality: the gap between what skills declare they need and what `config.yaml` currently installs.

## Out of Boundary

- Installing or repairing anything for the reader, or automating MCP registration.
- Fixing the `config.yaml` mismatches; the document only reports them.
- Rewriting `docs/host-runtime.md`, or duplicating its detection/envelope/capabilities content.
- Documenting dependencies of the non-local skills in `config.yaml` (Superpowers, Kiro, OpenKnowledge, Stitch, etc.) except where a local skill depends on one.

## Upstream / Downstream

- **Upstream**: the 13 `skills/**/SKILL.md` files, `skills/lib/host-runtime.sh` and vendored copies, `config.yaml` install states, `docs/host-runtime.md` as the contract reference, and the readers' agent hosts (Pi, or others under the configured `dirs`).
- **Downstream**: users and agents deciding whether a skill is runnable; future skills that must be added to the matrix; future work that flips `config.yaml` states so the known-gaps section can shrink.

## Existing Spec Touchpoints

- **Extends**: none. This is a new documentation boundary; no existing spec owns it.
- **Adjacent**: `docs/specs/ASK-3/`, `ASK-4/`, `ASK-5/` (host-runtime integration and its documentation), `docs/specs/ASK-14/` (metadata-driven skill uninstall — it changes install-state machinery, this document only reports today's states), `docs/specs/ASK-8/` (`kp-issue-finish` closeout verification).
- **Preserved, not reused**: `docs/specs/ASK-6/` is a stale spec for unrelated work ("Pi hook reporting blocked state to Herdr on ask_user_question"). It stays untouched; this work lives in the feature-named directory `.kiro/specs/skill-dependencies/`.

## Constraints

- Documentation-only change; no file under `skills/` may be modified, and no skill behavior may change.
- Every dependency claim must be traceable to a `SKILL.md`, a script, `config.yaml`, or `docs/host-runtime.md`; no invented MCP tools, CLIs, or environment variables.
- Required vs optional is judged from how the skill text phrases the dependency (hard stop versus fallback), and kept separate from install state, which belongs in Known gaps.
- Setup commands must be valid for this repository: `skill-manager-cli` syntax as documented in `README.md`, and MCP registration steps that match how this environment configures servers.
- `docs/host-runtime.md` remains the single source for the runtime contract; link to it and to its `unknown` stop condition instead of restating them.
- The issue must stay in `backlog` until the specification is complete and explicitly approved.
