# Technology Stack

## Architecture

The repository is primarily declarative and documentation-driven: skills are Markdown instruction sets, while `config.yaml` defines the desired installed state. Small shell and Python helpers implement host integration, session parsing, and repository tooling. Shared shell behavior is kept in a common source and vendored into dependent skills where installed skills must remain self-contained.

## Core Technologies

- **Languages**: Markdown for workflows and documentation; Bash for adapters and scripts; Python for parsers and contract tests; YAML for skill-manager configuration.
- **Runtime**: POSIX-oriented shell tools and Python 3. No application framework or package runtime is used.

## Key Libraries

Avoid adding a dependency when the task can be handled with the standard shell or Python libraries. External agent skills and MCP services are declared as workflow prerequisites rather than embedded as application dependencies.

## Development Standards

### Skill Authoring

Keep each local skill self-contained under `skills/<skill-name>/`. Preserve its established frontmatter keys and naming conventions. Put installation intent in `config.yaml` rather than adding a parallel automation path.

### Type Safety

Use Python type annotations for maintained Python helpers where practical. Keep shell interfaces explicit and preserve stable argument and JSON contracts.

### Shared Runtime

`skills/lib/host-runtime.sh` is the shared source for host-runtime behavior. Skills that depend on it vendor a copy so installed skill directories remain self-contained; update dependent copies together and follow `docs/host-runtime.md`.

### Code Quality

Keep each skill self-contained at install time. Treat `config.yaml` as the canonical install-state configuration; do not introduce parallel installation rules. When shared host-runtime behavior changes, update its vendored copies together and keep the contract documentation aligned.

### Testing and Validation

Python behavior and repository contracts are checked with `unittest` under `tests/`. Prefer the narrow test file covering the changed helper or contract. There is no separate build or lint command defined. Configuration changes can be validated with `skill-manager-cli apply --dry-run` when the CLI is available.

## Development Environment

### Required Tools

Use Python 3 for tests and scripts, Bash for shell helpers, and `skill-manager-cli` for applying or validating managed skill state. Individual skills may require additional tools or MCP services; `docs/skill-dependencies.md` is the prerequisite reference.

### Common Commands

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
skill-manager-cli apply --dry-run
skill-manager-cli apply
```

## Key Technical Decisions

- Installation intent is centralized in `config.yaml`, which avoids conflicting sources of truth.
- Keep external skill contents out of version control; configure their source and selected skills instead.
- Shared host behavior has a documented adapter contract; vendored copies keep published skill directories portable.
- Skills declare external prerequisites rather than silently assuming that a host, CLI, or MCP server is available.
- Contract tests focus on observable behavior and invariants at script boundaries.

---
_Updated 2026-12-31: based on current configuration, helper, and test conventions._