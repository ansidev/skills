# Research & Design Decisions: ASK-30

## Summary

Discovery type: **light** (extension of an existing adapter and an existing skill
family). The change extends `skills/lib/host-runtime.sh` with rename-capable
operations, adds one new `kp-issue-*` skill, and syncs the documented artifacts
that inventory skills. All findings come from the repository and the local
`herdr` CLI surface; no web research was needed.

The two decisions that shaped the design:

1. **Adapter base and sync.** `skills/kp-issue-finish/lib/host-runtime.sh` (984
   lines) is the newest copy — the only one with `hr_workspace_lookup_tui` and
   the two-state `worktree-lookup` parser — while `kp-issue-plan` and
   `kp-issue-start` share an older 922-line copy and `skills/lib/host-runtime.sh`
   differs from all of them. The new work reconciles from the finish copy and
   syncs every vendored copy, per `AGENTS.md`.
2. **The rename is one host-level compound operation, not a skill-side sequence.**
   Herdr's stale-`checkout_path` quirk requires four host commands in a fixed
   order (re-open, pane move, stub-tab close, old-workspace close). Putting that
   order in the adapter keeps host quirks out of SKILL.md prose and makes the
   sequence testable with call-log assertions.

## Research Log

### Herdr CLI surface for rename

Investigated: `herdr workspace --help`, `herdr worktree --help`, `herdr pane
--help`, `herdr tab --help`, and the `--help` of `workspace rename`,
`workspace get`, `worktree open`, `pane move`, `tab close`; read-only samples of
`herdr workspace list`, `herdr workspace get wKE`, `herdr worktree list`, and
`herdr pane list --workspace wKE`.

Findings:

- `herdr workspace rename <WORKSPACE_ID> <LABEL>...` exists and changes only the
  label. There is no workspace command that changes the linked checkout path.
- `herdr workspace get <workspace_id>` returns
  `.result.workspace.{workspace_id,label,active_tab_id,worktree.checkout_path}` —
  exactly the two fields the verification checklist must read.
- `herdr worktree open --workspace <parent> --path <path> --label <text>
  [--no-focus]` opens an existing checkout as a **new** workspace; workspace id
  comes from the same `.result.workspace.workspace_id` shape the adapter already
  parses.
- `herdr pane list --workspace <id>` returns pane ids (`wKE:p1`) plus `tab_id`
  and `cwd`; `herdr pane move <PANE_ID> --new-tab --workspace <ID>` moves a pane
  into a new tab of the target workspace.
- `herdr tab close <tab_id>` and `herdr workspace close <id>` exist; closing a
  workspace is already wrapped by the adapter.

Implication: one compound `worktree-rename` op is the right seam for
`herdr-tui`; `workspace-get` gives verification a typed read instead of parsing
`workspace list` in the skill.

Source: `herdr` CLI help output and read-only JSON samples, 2026-12-18.

### Adapter inventory and vendored-copy drift

Investigated: `skills/lib/host-runtime.sh`, `skills/kp-issue-*/lib/host-runtime*`
and their git history (`d9df405`, `cfb5a76`, `97ea5d1`, `ca3f8e3`, `08b642d`,
`93b767e`, `de4fb5d`, `cb22b0e`), plus `tests/test_host_runtime.py`.

Findings:

- Four `host-runtime.sh` copies across `skills/lib` and three dependent skills;
  three distinct checksums, none equal to the shared copy.
- The `host-runtime` wrapper (276 B) is byte-identical in all four locations.
- `kp-issue-finish/lib/workspace-id-for-path.sh` is a finish-only helper named by
  its SKILL.md; other skills do not ship it.
- `tests/test_host_runtime.py` loops over `("kp-issue-plan", "kp-issue-start",
  "kp-issue-finish")` for the vendored diagnostics test and over
  `(CLI, kp-issue-start/lib, kp-issue-finish/lib)` for the truthy env marker
  test; both loops must include the new skill once it vendors its copy.
- Each `kp-issue-*` skill has `scripts/script.sh`, a compatibility wrapper that
  sources the **shared** `../../lib/host-runtime.sh` and restricts ops via an
  allowlist.

Implication: the new skill must ship the same four files a sibling ships
(`SKILL.md`, `lib/host-runtime`, `lib/host-runtime.sh`, `scripts/script.sh`), and
the reconcile-and-sync step is part of the design boundary.

Source: `skills/**/lib/host-runtime*`, `tests/test_host_runtime.py`.

### Existing skill document conventions

Investigated: `skills/kp-issue-start/SKILL.md`, `skills/kp-issue-finish/SKILL.md`,
`skills/kp-issue-plan/SKILL.md`, and the sibling specs `docs/specs/ASK-28/`,
`docs/specs/ASK-29/`.

Findings:

- Frontmatter keys in use: `name`, `description`, `license` (start/finish also
  carry `metadata.local-path` or nothing; `kp-issue-start` has only
  name/description/license). `kp-issue-rename` follows the minimal
  `name`/`description`/`license` form.
- Section order: `# <skill-name>` → `## When to use` → `## Arguments` (invocation
  line, argument table, parsing rules) → `## Rules` (numbered, MUST/NEVER, one
  rule for the adapter boundary) → workflow sections → a fresh-evidence
  verification checklist.
- Skills reference `<skill-directory>/lib/host-runtime` as a placeholder path and
  state that a missing adapter is a stop condition; they never contain literal
  `herdr …` / `hc …` invocations. `tests/test_issue_skills.py` asserts those
  forbidden strings.
- The manual precedent `7798faa` (ASK-28 spec folder rename) touched
  `brief.md`, `design.md`, `requirements.md`, `research.md`, `tasks.md`, and
  `spec.json` — titles, `spec.json.name`, and path references — 19 lines each
  way.

Source: `skills/kp-issue-*/SKILL.md`, `git show 7798faa`.

### Documentation and inventory touchpoints

Investigated: `docs/skill-dependencies.md`, `docs/host-runtime.md`, `config.yaml`,
`README.md`, `AGENTS.md`.

Findings:

- `docs/skill-dependencies.md` states "the 13 local skills", lists the inventory
  under the stamp, and gives each skill a matrix row plus a `### <name>` heading.
  Adding a skill means: matrix row, per-skill section, `## Scope` count, the
  "Host runtime" shared-prerequisite `Required by:` list, the inventory count
  sentence, and a refreshed `Verified against base commit … on … (UTC)` line.
- `docs/host-runtime.md` has no per-op subsections: an op is added by editing the
  operations table, the capabilities matrix, the error-code table, and (when it
  carries a safety rule) a safety invariant bullet.
- `config.yaml` registers local skills under the `repo: ./` local provider; the
  `kp-issue-*` entries use `state: installed`.

Source: `docs/skill-dependencies.md`, `docs/host-runtime.md`, `config.yaml`.

### Test conventions

Investigated: `tests/test_host_runtime.py`, `tests/test_issue_skills.py`,
`tests/test_kp_issue_plan_zoxide.py`.

Findings:

- Plain `unittest`, hermetic `PATH` (`stub dir:/usr/bin:/bin`), `HERDR_ENV`
  removed from the base env, `stub()` writes fake binaries, `fixture_repo()`
  creates a real git repo with an empty seed commit.
- Host behavior is asserted through call-log substrings on exact commands, and
  envelope equality (`{"ok": True, "runtime": …, "op": …, "data": …}`).
- SKILL.md assertions are content probes (required phrases present, forbidden
  host-binary strings absent).

Implication: rename ops get stub `herdr`/`git` binaries with call-log assertions
on the fixed command order; the skill gets content probes plus script-wrapper
behavior tests.

Source: `tests/test_*.py`.

## Design Synthesis

### Generalization

Every propagation target is an artifact keyed by one issue key, and the skill is
always given an explicit `(from, to)` pair. The adapter options are therefore
`--from`/`--to` rather than reusing `--issue`, so the same ops serve any future
key migration (for example a repo-prefix change) without assuming "the issue
that was renamed is the one we are standing in".

### Build vs. adopt

Adopt the host's own commands (`git branch -m`, `git worktree move`, `herdr
worktree open`, `herdr pane move`, `herdr tab close`, `herdr workspace
rename/close/get`) and extend the existing adapter instead of writing a new tool.
No new dependency is added; `python3` is already required by the adapter's JSON
parsers.

### Simplification

Three ops, not a generic "artifact rename" framework:

- `worktree-rename` — the one compound op that absorbs the Herdr quirk.
- `workspace-get` — a read used by the verification checklist.
- `workspace-rename` — the label repair path used when the relinked workspace
  label still differs.

Desktop refuses the rename before mutating (`RUNTIME_UNSUPPORTED`) because it has
no relinkable workspace record; the skill reports the refusal. Outside performs
git-only rename and reports that no host workspace exists. No rollback framework
is designed: every failure envelope names the stage that failed and the skill
reports it so the operator can inspect the half-renamed state.

### Design Decisions

- **Base and sync**: reconcile from `kp-issue-finish/lib/host-runtime.sh` into
  `skills/lib/host-runtime.sh`, add the three ops, then copy the result to every
  vendored `lib/host-runtime.sh` (plan, start, finish, rename). `workspace-id-for-path.sh`
  stays finish-only.
- **Run from outside the moved worktree**: the skill may be invoked from inside
  the worktree it moves. All adapter git work runs against the main checkout
  (`--repo`), and post-move commands use absolute paths under the new worktree
  path; the skill never relies on its own cwd surviving the move.
- **Hidden maximum**: the spec folder scan only auto-renames an unambiguous match;
  ambiguity and absence stop and ask.
