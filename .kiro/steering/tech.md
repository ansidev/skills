# Technology Stack

## Architecture

The project is a configuration-driven collection of agent instructions and supporting automation. Skills are primarily Markdown with YAML frontmatter; shell and Python scripts provide shared runtime behavior and repository tooling. `config.yaml` is the canonical declaration of managed skill sources, selections, destinations, and desired states.

## Core Technologies

- **Languages**: Markdown, YAML, Bash, and Python 3.
- **Runtime**: POSIX-style shell and Python 3 for supporting scripts and tests.
- **Framework**: No application framework; skills run within their target agent hosts.

## Development Standards

### Skill Authoring

Keep each local skill self-contained under `skills/<skill-name>/`. Preserve its established frontmatter keys and naming conventions. Put installation intent in `config.yaml` rather than adding a parallel automation path.

### Shared Runtime

`skills/lib/host-runtime.sh` is the shared source for host-runtime behavior. Skills that depend on it vendor a copy so installed skill directories remain self-contained; update dependent copies together and follow `docs/host-runtime.md`.

### Testing and Validation

Python tests live under `tests/` and use `unittest`. There is no separate build or lint command defined. Validate configuration changes with `skill-manager-cli apply --dry-run`.

## Development Environment

### Required Tools

- Python 3 for repository tests and Python helpers.
- `skill-manager-cli` for applying and previewing configured skill state.

### Common Commands

```sh
skill-manager-cli apply --dry-run
skill-manager-cli apply
python3 -m unittest discover -s tests -p 'test_*.py'
```

## Key Technical Decisions

- Keep `config.yaml` as the single source of truth for managed skill state.
- Keep external skill contents out of version control; configure their source and selected skills instead.
- Keep local skill directories self-contained for reliable installation into agent-specific destinations.

---
_Updated: 2026-12-31. Document standards and patterns, not every dependency._
