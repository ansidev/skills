# Requirements: skill-dependencies

## Project Description

The 13 local skills in `skills/` describe their workflows but never state what must already exist for those workflows to run. Users and agents discover a missing prerequisite only when a step fails mid-workflow: `kp-issue-plan` invoked without the Kanpal MCP server, `ad-research` invoked without the `researcher` and `add-knowledge` skills, `agent-read-session` invoked without the `pi` or `opencode` CLI. This specification covers a single reference document that states, per local skill, what must be present before the skill can run, how to set it up, which prerequisites are shared, where the repository's current configuration contradicts the requirements, and how to recover from the failure each missing prerequisite causes.

## Boundary Context

- **In scope**: one dependency reference document, plus links to it from `README.md` and `AGENTS.md`.
- **Out of scope**: any edit under `skills/`, any change to install state in `config.yaml`, any lint/CI/validation tooling, and any change to skill behavior.
- **Adjacent expectations**: `docs/host-runtime.md` stays the single source for the host-runtime contract; `config.yaml` stays the single source for install state. The new document links to both and reports on the second, without duplicating or repairing either.

## Requirements

### Requirement 1: Prerequisite checklist is discoverable before a skill is invoked

**Objective:** As a user or agent new to this repository, I want to reach the prerequisite checklist from the documents I read first, so that I can check dependencies before invoking a skill rather than recovering from a failure mid-workflow.

#### Acceptance Criteria

1. The repository shall provide a single dependency reference document that states, for every local skill, the prerequisites that must be present before the skill is invoked.
2. When a reader opens `README.md`, the README shall link to the dependency document from the section that covers installing and managing skills.
3. When a reader opens `AGENTS.md`, the AGENTS document shall link to the dependency document from the section that describes repository layout and documentation.
4. The dependency document shall be reachable from each entry point with a single link, without requiring the reader to open a third document first.
5. Where a reader wants only one skill's prerequisites, the dependency document shall let that reader locate the skill without reading the whole document.

### Requirement 2: Coverage claims the complete local inventory

**Objective:** As a reader, I want confidence that the checklist is exhaustive, so that I do not treat an unlisted skill as having no prerequisites.

#### Acceptance Criteria

1. The dependency document shall cover every local skill directory present in `skills/`: `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr`, `add-knowledge`, `agent-read-session`, `kp-issue-finish`, `kp-issue-new`, `kp-issue-plan`, `kp-issue-start`, `kp-project-new`, `wt-commit`, and `wt-rebase`.
2. The dependency document shall name the commit and date against which its inventory and dependency claims were verified, so that a reader can judge whether the document predates a skill they are about to use.
3. If a documented skill is absent from the repository, the dependency document shall state that absence rather than silently omitting the skill from the inventory.

### Requirement 3: Summary matrix supports scanning across skills

**Objective:** As a reader who has not yet chosen a skill, I want one table that shows what every skill needs, so that I can pick a skill whose prerequisites I already satisfy.

#### Acceptance Criteria

1. The dependency document shall present a summary matrix with one row per local skill.
2. The summary matrix shall provide a column for each prerequisite category: MCP servers and tools, sibling skills, CLI tools, environment variables, and host runtime.
3. The summary matrix shall mark every listed dependency as required or optional.
4. When a skill has no dependency in a given category, the summary matrix shall state that absence explicitly instead of leaving the cell empty, so that "none" is distinguishable from "not investigated".
5. When a reader reads a single row, the summary matrix shall show all prerequisite categories for that skill in that row.

### Requirement 4: Per-skill sections give the concrete dependency and the setup action

**Objective:** As a reader who has chosen a skill, I want the exact dependency names and the command that satisfies each one, so that I can complete setup without guessing.

#### Acceptance Criteria

1. Each per-skill section shall list the concrete dependency identifiers as the skill itself names them, including exact MCP tool names, exact sibling skill names, exact CLI binaries, and exact environment variables.
2. Each per-skill section shall state why the skill needs each listed dependency, in terms of the workflow step that fails without it.
3. Each required dependency shall be paired with a setup action that a reader can execute in this repository, expressed with the documented `skill-manager-cli` syntax or the MCP registration procedure that applies to that dependency.
4. Where a dependency is optional or has a fallback, the per-skill section shall state what degrades or what fallback applies when the dependency is absent.
5. Each per-skill section shall identify the host-runtime dependency of that skill, including whether the skill vendors the shared adapter and which adapter operations it calls.
6. The per-skill sections shall not instruct the reader to modify files under `skills/`.

### Requirement 5: Shared prerequisites are documented once

**Objective:** As a reader setting up several skills, I want the prerequisites they share described in one place, so that I do not repeat the same installation steps per skill.

#### Acceptance Criteria

1. The dependency document shall describe the Kanpal MCP server prerequisite, including how it is registered and which environment variable supplies its token.
2. The dependency document shall describe the `kb-okf` MCP server prerequisite, including that some of its tool calls require a working directory.
3. The dependency document shall identify which skill repositories declared in `config.yaml` supply prerequisites for local skills, covering the Superpowers, Kiro, `gh-axi`, and `researcher` repositories.
4. The dependency document shall link to `docs/host-runtime.md` as the host-runtime contract and shall state the stop condition that applies when runtime detection cannot establish a host.
5. The dependency document shall not restate the runtime detection order, envelope shape, capabilities matrix, or operation-to-command mappings that `docs/host-runtime.md` already defines.
6. When a per-skill section references a shared prerequisite, it shall reference the shared section instead of repeating its setup steps.

### Requirement 6: Known gaps distinguish what a skill needs from what is installed

**Objective:** As a reader whose setup follows this repository's configuration exactly, I want to be told where that configuration does not satisfy a skill's stated requirement, so that I do not assume a documented-but-uninstalled skill is runnable.

#### Acceptance Criteria

1. The dependency document shall list every prerequisite whose configured install state does not satisfy the skill's stated requirement, as observed in `config.yaml` at the documented verification point.
2. The dependency document shall name the skills `ad-implement` requires that `config.yaml` marks as uninstalled, listing each one individually together with the action that installs it.
3. The dependency document shall list the `ad-implement`, `ad-investigate`, `ad-research`, and `ad-review-pr` local skills as uninstalled in their repository's configured state, and shall state whether that install state prevents invocation.
4. The dependency document shall state that the gaps are reported as findings, and that resolving them is out of this document's scope.

### Requirement 7: Troubleshooting pairs each failure with its recovery

**Objective:** As a reader whose invocation already failed, I want to match the failure I saw to a recovery step, so that I do not need to re-read the whole document.

#### Acceptance Criteria

1. The dependency document shall provide troubleshooting entries for an invalid or revoked Kanpal MCP token.
2. The dependency document shall provide a troubleshooting entry for a `kb-okf` tool call that fails because no working directory was supplied.
3. The dependency document shall provide a troubleshooting entry for a missing vendored `lib/host-runtime` adapter in an installed skill directory.
4. The dependency document shall provide a troubleshooting entry for a missing `herdr` or `hc` binary while the session reports a terminal-UI marker, producing an unresolved runtime.
5. Each troubleshooting entry shall state the observable symptom, the cause, and the resolution, in that order.

### Requirement 8: Documentation-only change with traceable claims

**Objective:** As a maintainer of this repository, I want the dependency document to be evidence-based and change nothing else, so that I can trust it and review it cheaply.

#### Acceptance Criteria

1. Every dependency claim in the document shall be traceable to a skill file, a skill script, `config.yaml`, or `docs/host-runtime.md`; the document shall not include a dependency that no source names.
2. The document shall classify a dependency as required or optional according to how the skill text phrases it — a hard stop versus a fallback — and shall not derive that classification from install state.
3. The change shall not modify any file under `skills/`, shall not change install state in `config.yaml`, and shall not alter skill behavior.
4. The change shall not introduce a lint step, a CI check, or a frontmatter metadata requirement.
5. The change shall preserve existing content in `README.md` and `AGENTS.md`, adding only the links described in Requirement 1.
