# Project Structure

## Organization Philosophy

Organize by the unit a user installs or maintains. Each directory under `skills/` is a skill package with its own entrypoint and, when needed, command instructions and bundled helpers. Repository-wide configuration, shared source, documentation, hooks, and tests live at the root by responsibility.

## Directory Patterns

### Skill Packages
**Location**: `skills/<skill-name>/`
**Purpose**: Self-contained skill instructions and only the helpers required by that skill.
**Example**: `skills/kp-issue/` uses a dispatcher entrypoint, command-specific Markdown workflows, and a bundled host adapter.

### Shared Sources and Vendored Runtime
**Location**: `skills/lib/` and dependent skill `lib/` directories
**Purpose**: Keep canonical reusable helper sources while copying required runtime code into installed skill packages that must work independently. Update dependent copies together.
**Example**: `skills/lib/host-runtime.sh` and its `kp-issue` copy.

### Repository Support
**Location**: `config.yaml`, `docs/`, `tests/`, and `hooks/`
**Purpose**: Define installation state, explain repository-wide contracts and prerequisites, verify behavior, and hold host-specific integration hooks.

## Naming Conventions

- **Skill directories and helper scripts**: lowercase kebab-case.
- **Skill entrypoints**: `SKILL.md` within each skill directory.
- **Command workflows**: descriptive lowercase kebab-case Markdown files, grouped beneath the owning skill's `commands/` directory.
- **Python tests**: `test_*.py` under `tests/`; test modules use `unittest`.

## Import Organization

Shell and Python helpers resolve files from their own location or the repository root rather than assuming the caller's working directory. Keep installed skill references within that skill's directory; shared-source paths are for repository maintenance, not runtime dependencies of installed packages.

## Code Organization Principles

- Keep user-facing workflow instructions and runtime requirements close to the skill that owns the invocation.
- Keep reusable host operations behind the documented adapter boundary instead of duplicating host-specific commands in workflows.
- Keep repository-wide policy in the canonical configuration or the relevant shared documentation, not in parallel per-skill copies.
- Keep generated installations and external skill contents out of the maintained source tree, according to repository ignore rules.
- Add files where their ownership is clear; existing patterns should absorb new skills or helpers without requiring a directory inventory update.

---
_Updated 2026-12-31: based on the repository's skill packages, shared adapter, docs, hooks, and test layout._