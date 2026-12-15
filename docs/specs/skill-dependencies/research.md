# Research & Design Decisions: skill-dependencies

## Summary

- **Feature**: `skill-dependencies`
- **Discovery Scope**: Simple Addition (documentation-only; no existing spec covers it)
- **Key Findings**:
  - Every MCP-configuration statement in the new document must be written from scratch: `KANPAL_MCP_TOKEN`, `mcpServers`, `~/.pi/agent/mcp.json`, and any `kanpal`/`kb-okf` registration procedure are absent from the entire repository (greps for `KANPAL` → 0 matches).
  - The issue's dependency table is directionally right but incomplete in four places: `ad-investigate` does have an external requirement (`superpowers:systematic-debugging`, uninstalled), `ad-review-pr`'s optional `gh-axi` is uninstalled, `kp-issue-start` requires a `spec-driven-development` skill that `config.yaml` never declares, and `kp-issue-plan` has a hard `zoxide` dependency through `scripts/zx-import.sh`.
  - The four vendored host-runtime adapters are **not** identical (881 / 922 / 922 / 984 lines), so the document must not claim they are interchangeable copies.
  - `docs/host-runtime.md` already owns the runtime contract, the `unknown` stop condition, and the `wt` optional integration; the new document must link to it and must not restate it.
  - `ad-review-pr` points readers at `skills/ad-review-output-format.md`, which does not exist; the file lives at the repository root. This is a defect in `skills/`, so it is reported, not fixed.

## Research Log

### Existing documentation surface

- **Context**: Requirement 1 needs a link target that reads naturally in `README.md` and `AGENTS.md`.
- **Sources Consulted**: `README.md` (66 lines), `AGENTS.md` (28 lines), `.github/copilot-instructions.md`, `find . -name 'mkdocs*' -o -name 'docusaurus*'`.
- **Findings**:
  - `README.md` has no `docs/` link at all; its sections are `# ansidev's skills`, `## Manage skills`, `## Skill desired state`, `## Contact`, `## License`.
  - `AGENTS.md` already links a `docs/` file inline: line 10 ends `(see docs/host-runtime.md)`. Its `## Layout` list ends with `- hooks/, docs/ — agent hooks and specs/host-runtime documentation.` (line 13).
  - No documentation site, nav file, or index page exists.
- **Implications**: `README.md` gets a new short subsection after `## Skill desired state` and before `## Contact`; `AGENTS.md` gets the link appended to the existing `docs/` layout bullet. No new navigation mechanism is introduced.

### Per-skill dependency inventory

- **Context**: Requirements 2, 3, 4 and 8 need exact identifiers; guessing is prohibited.
- **Sources Consulted**: all 13 `skills/*/SKILL.md` files in full, `skills/lib/host-runtime.sh`, the three vendored copies, `skills/*/scripts/*`, `config.yaml`.
- **Findings**: recorded as the authoritative content contract in `design.md` → *Per-skill content contract*, with `path:line` evidence per claim.
- **Implications**: The document's matrix and per-skill sections are generated from that table, not from the issue description. Where the issue and the files disagree, the files win and the difference is noted as a correction.

### Install-state reality versus stated requirements

- **Context**: Requirement 6 needs the full gap list, not only `ad-implement`'s.
- **Sources Consulted**: `config.yaml` `skills:` blocks, `README.md` lines 39–57 for `state` defaults.
- **Findings**:
  - `obra/superpowers`: `test-driven-development` and `verification-before-completion` installed; `dispatching-parallel-agents`, `using-git-worktrees`, `requesting-code-review`, `finishing-a-development-branch`, `systematic-debugging` all `uninstalled`.
  - `kunchenguid/gh-axi`: `gh-axi` `uninstalled`.
  - Local repository block (`repo: ./`, `provider.type: local`): `ad-implement`, `ad-investigate`, `ad-research`, `ad-review-pr` are `uninstalled`; the other nine local skills are `installed`.
  - `spec-driven-development` (required by `kp-issue-start`) appears in no repository block at all.
  - `researcher` is declared with no `state` key, so it defaults to installed.
- **Implications**: Four distinct gap classes must be reported: uninstalled dependency, undeclared dependency, uninstalled local skill, and optional dependency whose conditional path is unavailable.

### Host-runtime claims

- **Context**: Requirement 5.4–5.5 forbids restating the contract, but Requirement 4.5 requires naming each skill's runtime dependency.
- **Sources Consulted**: `docs/host-runtime.md` headings and body, `skills/lib/host-runtime.sh` (881 lines), `skills/kp-issue-plan/lib/host-runtime.sh` (922), `skills/kp-issue-start/lib/host-runtime.sh` (922), `skills/kp-issue-finish/lib/host-runtime.sh` (984), the four `scripts/script.sh` wrappers.
- **Findings**:
  - `kp-issue-plan` calls `detect`, `worktree-lookup`, `worktree-create`, `planning-context`, `agent-start`; stops on a missing adapter or `runtime: "unknown"`; `outside` cannot start an agent.
  - `kp-issue-start` calls `detect`, `worktree-lookup`, `agent-start`; treats `outside` as "proceed inline"; must not create a worktree.
  - `kp-issue-finish` calls `detect`, `worktree-lookup`, `workspace-lookup`, `workspace-close`, `worktree-remove`; also vendors `lib/workspace-id-for-path.sh`; a missing adapter degrades to git-only cleanup.
  - `kp-issue-new` describes the adapter in prose but vendors no `lib/`.
  - `workspace-lookup` exists only in the canonical adapter and the `kp-issue-finish` copy.
- **Implications**: The per-skill sections state each skill's vendored-or-not status, its operation list, and its stop conditions, and link to `docs/host-runtime.md` for the contract. The document must not describe `HERDR_ENV`/`herdr`/`hc` detection semantics again, only point at them.

### MCP configuration surface

- **Context**: Requirement 5.1–5.2 must give setup actions, and the repository offers nothing to copy.
- **Sources Consulted**: greps for `KANPAL`, `mcpServers`, `.pi/agent/mcp`, `kb-okf` across the tracked tree.
- **Findings**: `KANPAL` → 0 matches; `mcpServers`/`mcp.json` → 0 matches; `kb-okf` appears only as a usage instruction inside `add-knowledge` and `kp-issue-finish`; `kanpal` appears only as "MUST use available tools from `kanpal` MCP". The managed agent runtime fact (`~/.pi/agent/mcp.json`) comes from Kanpal's own agent record, not from this repository.
- **Implications**: The shared-prerequisites section states the server registration location and the token variable as setup instructions, marks them as environment-provided rather than repo-provided, and gives a verification step (call a read-only tool and check for an auth error) instead of a config snippet that this repo cannot validate.

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Single reference doc | One `docs/skill-dependencies.md`: matrix → shared → per-skill → gaps → troubleshooting | One lookup place; matches the issue; cheap to review | Grows with skill count; can drift | Selected |
| Split doc (`docs/setup.md` + dependency doc) | Shared setup extracted | Reusable setup content | Splits one question across two files; invents a cross-doc convention the issue did not ask for | Rejected |
| Generated/validated matrix | Script or test derives the matrix from `SKILL.md` | Drift-resistant | Requires parsing prose; the issue rules out validation tooling | Rejected (non-goal) |
| Per-skill dependency files under `skills/` | Each skill declares its own prerequisites | Lives next to the skill | Modifies `skills/`, which is explicitly out of scope | Rejected (non-goal) |

## Design Decisions

### Decision: Reading order of the single document

- **Context**: Two reader intents must both work: "which skill can I run?" and "the skill I picked says I need X".
- **Alternatives Considered**:
  1. Per-skill sections first, matrix last
  2. Matrix first, then shared prerequisites, then per-skill sections, then gaps, then troubleshooting
  3. Alphabetical per-skill sections only, with a short index
- **Selected Approach**: Option 2.
- **Rationale**: A reader who does not yet know which skill to use scans one table; a reader who already chose a skill jumps by heading. Shared prerequisites sit between so per-skill sections can reference them instead of repeating setup steps (Requirement 5.6).
- **Trade-offs**: The document is long; a heading-level index at the top is required to keep navigation cheap.
- **Follow-up**: Verify during review that each of the 13 skill headings is unique and matches the directory name exactly.

### Decision: Required versus optional classification rule

- **Context**: Requirement 8.2 forbids deriving the classification from install state, and several skills use conditional language.
- **Selected Approach**: Classify from the skill's own phrasing and control flow. *Required* = the skill cannot complete its main workflow without it, or the text says `MUST` / `REQUIRED SUB-SKILL` / "do not use as fallback". *Optional* = the skill documents a fallback or a conditional path (for example `gh-axi` only when the host is GitHub and `git` otherwise; `wt` when installed, plain git otherwise; `outside` handled explicitly).
- **Rationale**: Keeps the document truthful when `config.yaml` changes, and keeps the gap section the only place install state appears.
- **Trade-offs**: A dependency can be required yet undocumented as such; in that case the section states the observed behavior and flags the ambiguity rather than inventing a severity.
- **Follow-up**: Any dependency whose classification is ambiguous is listed in the design's content contract with its evidence line, so review can check it.

### Decision: Absence and verification markers

- **Context**: Requirement 3.4 needs "none" distinguishable from "not investigated"; Requirement 2.2 needs a verification stamp.
- **Selected Approach**: A legend at the top defines three cell forms — `name (required)`, `name (optional)`, and `— none` — and no cell may be blank. A "Verified against" line states the short commit and date on which the inventory was checked, plus the one-line command used to reproduce the inventory (`ls skills/`).
- **Rationale**: Costs one paragraph, removes the main misreading risk of a matrix, and makes drift visible without automation.
- **Trade-offs**: The stamp ages; it is a claim about a commit, not a guarantee.
- **Follow-up**: Confirm during review that the stamped commit is the commit the document was authored in, or that the document says it was written before the first commit in that worktree and names the base commit instead.

## Risks & Mitigations

- Risk: The document silently drifts from `skills/**/SKILL.md` after a skill changes. — Mitigation: verification stamp plus a maintenance note listing what invalidates the matrix; the stamp names the inventory command.
- Risk: Restating host-runtime detection, envelope, or capabilities content and creating a second source of truth. — Mitigation: Requirement 5.5, enforced in review by grepping the new document for the detection table's distinctive terms and requiring links instead.
- Risk: Reporting install state as if it were a requirement, or vice versa. — Mitigation: the classification rule above, and the gap table is the only section that mentions `state:`.
- Risk: Documenting an MCP registration procedure that does not match this environment. — Mitigation: state the location and the token variable as environment-provided, mark it as not repo-validated, and give a verification call instead of a fabricated config file.
- Risk: Scope creep into fixing the `config.yaml` mismatches or the `ad-review-pr` output-path defect. — Mitigation: Requirement 6.4 and 8.3; the gap table has a "reported, not fixed" column.

## References

- `README.md` lines 5–57 — `skill-manager-cli` command syntax and `state` semantics, the only install instructions the repo provides.
- `AGENTS.md` line 10 and line 13 — existing `docs/` link precedent and the docs layout bullet.
- `docs/host-runtime.md` — the runtime contract the new document links to (headings: Runtime detection, The envelope contract, Operations and command mappings, Capabilities matrix, Error codes, Safety invariants, Adding a new host runtime).
- `config.yaml` — declared skill repositories and per-skill `state`, the evidence for the gap table.
- `skills/**/SKILL.md` — the only source for what each skill requires.
