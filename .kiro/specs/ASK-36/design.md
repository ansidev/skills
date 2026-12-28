# Design: ASK-36

## Overview

Migrate the `kp-issue-rename` workflow to the `kp-issue rename` subcommand. The
canonical instructions already live at `skills/kp-issue/commands/rename.md`; this
change updates that file's title and invocation, and retargets the rename-facing
tests to the canonical file and the `kp-issue` bundled assets. No workflow
semantics change.

## Boundary Commitments

**This spec owns**
- The content of `skills/kp-issue/commands/rename.md` (title, invocation,
  self-references).
- The rename-facing assertions in `tests/test_issue_skills.py`.
- The rename-workflow adapter references in `tests/test_host_runtime.py`
  (`detect` coverage for the rename entrypoint).

**This spec does not own**
- The legacy `skills/kp-issue-rename/` directory, including its adapter copy and
  script wrapper. Those remain until ASK-37, so tests that assert the legacy
  copies stay as they are.
- `config.yaml`, `AGENTS.md`, `docs/host-runtime.md`, `docs/skill-dependencies.md`,
  `README.md` (ASK-38).
- The `start` and `finish` subcommands (ASK-35).
- Adapter, script, and rename runtime behavior.

**Allowed dependencies**
- `skills/kp-issue/SKILL.md` dispatcher, which binds `<skill-directory>` to the
  `kp-issue` directory before loading `commands/rename.md`.
- `skills/kp-issue/lib/host-runtime` and `skills/kp-issue/scripts/script.sh`,
  bundled by ASK-33.

**Revalidation triggers**
- Any change to the rename pre-flight, conflict, or non-goal wording requires
  re-reading the stop-condition tests.
- ASK-37 removing `skills/kp-issue-rename/` requires dropping the remaining
  legacy-copy assertions in `tests/test_host_runtime.py`.

## Architecture

The dispatcher routes `rename` to `<skill-directory>/commands/rename.md`. That
file is a self-contained instruction set that calls only
`<skill-directory>/lib/host-runtime`. Tests read the canonical command file
directly and execute the bundled wrapper as the adapter entrypoint, so they
verify the shipped `kp-issue` contract instead of the legacy skill.

```mermaid
flowchart LR
  D[kp-issue dispatcher] -->|rename| C[commands/rename.md]
  C -->|bash lib/host-runtime| A[bundled adapter]
  T[tests] -->|read| C
  T -->|exec| A
```

## File Structure Plan

| Path | Action | Responsibility |
| ---- | ------ | -------------- |
| `skills/kp-issue/commands/rename.md` | Modify | Canonical `rename` instructions: title, invocation line, and self-references |
| `tests/test_issue_skills.py` | Modify | Rename document contract, stop-condition, non-goal, and wrapper assertions retargeted to `commands/rename.md` and `skills/kp-issue/` |
| `tests/test_host_runtime.py` | Modify | Rename-entrypoint `detect` coverage and the vendored-copy list point at the `kp-issue` bundled adapter |

## Components and Interfaces

### `commands/rename.md`
- **Invocation**: `/kp-issue rename --from <old-key> --to <new-key> [--spec <folder>] [--repo <main-checkout>]`.
- **Title**: `# kp-issue rename`.
- **Host operations**: only `bash <skill-directory>/lib/host-runtime <op> ...`,
  with `<skill-directory>` bound by the dispatcher to `skills/kp-issue`.
- **Preserved**: argument parsing, pre-flight order, conflict checks, the report
  template, and non-goals.

### Test updates
- `test_kp_issue_rename_skill_document_*`: read `skills/kp-issue/commands/rename.md`
  and assert `/kp-issue rename` in the invocation line. The stop-condition,
  non-goal, and no-direct-host assertions keep their phrases.
- `test_kp_issue_rename_wrapper_*`: run the `kp-issue` wrapper
  (`skills/kp-issue/scripts/script.sh`) with the same ops. The `kp-issue-rename`
  wrapper tests move to the `kp-issue` wrapper.
- `test_host_runtime.py` `detect` coverage: replace the rename entry with
  `skills/kp-issue/lib/host-runtime`.
- The vendored-copy and `hr_diagnostic` checks keep the legacy rename copy until
  ASK-37, and add the `kp-issue` copy so both stay byte-identical.

## Error Handling

- The command file is text. Stop conditions are preserved verbatim, so there is
  no new runtime error path.
- A test that cannot find a phrase must fail with the missing phrase, not pass
  silently.

## Testing Strategy

- Document contract test: `commands/rename.md` contains `/kp-issue rename`
  invocation and the same report and pre-flight headings.
- Stop-condition test: the missing-argument, Kanpal-issue-not-found, adapter-missing,
  `runtime: "unknown"`, and `DETECT_FAILED` phrases still appear in the canonical file.
- Non-goal test: the three non-goal phrases still appear.
- Wrapper test: `kp-issue` wrapper accepts `workspace-get` and `detect`, rejects
  `bogus` with the same error code, and lists the rename ops.
- Host-runtime test: `detect` through `skills/kp-issue/lib/host-runtime` reports
  `runtime: "outside"` in the fixture repo, as the legacy copy does.
- Byte-identity test: the `kp-issue` adapter copy matches the canonical copy.

## Migration Plan

1. Edit `commands/rename.md` title and invocation.
2. Retarget rename tests in `tests/test_issue_skills.py` and `tests/test_host_runtime.py`.
3. Run `python3 -m unittest discover -s tests -p 'test_*.py'` once after the last edit.
