# Project Structure

## Organization Philosophy

The repository separates local skill packages, shared implementation support, repository automation, and documentation. Skills are the primary unit of organization; each skill owns its instructions and any support files needed to run independently after installation.

## Directory Patterns

### Local Skills
**Location**: `skills/<skill-name>/`
**Purpose**: Self-contained skill instructions and skill-specific resources.
**Example**: `skills/<skill-name>/SKILL.md` contains YAML frontmatter followed by Markdown instructions.

### Shared Skill Support
**Location**: `skills/lib/` and dependent skill-local `lib/` directories
**Purpose**: Canonical shared helpers plus vendored copies where installed skills must remain self-contained.
**Example**: Update the canonical host-runtime helper and its dependent copies together, following `docs/host-runtime.md`.

### Repository Support
**Location**: `docs/`, `hooks/`, and `tests/`
**Purpose**: Explain repository workflows and dependencies, provide hooks, and test repository helpers and skill contracts.

## Naming Conventions

- **Skill directories**: lowercase kebab-case names.
- **Skill entry point**: `SKILL.md` within each skill directory.
- **Supporting files**: descriptive names that follow the conventions of their language and neighboring files.

## Configuration and Imports

`config.yaml` at the repository root declares managed sources, desired skill state, and agent destination directories. Keep installation behavior in this configuration rather than duplicating it in scripts. Shell helpers used by multiple skills should follow the canonical-plus-vendored-copy pattern so installed skills do not depend on repository-relative paths.

## Code Organization Principles

- Keep each skill's instructions and runtime requirements close to that skill.
- Put cross-skill reusable behavior in shared support, and synchronize any required vendored copies.
- Keep generated installations and external skill contents out of the maintained source tree, according to repository ignore rules.
- Keep `.kiro/steering/` focused on durable project patterns; it is project memory, not a catalog of files.

---
_Updated: 2026-12-31. Describe patterns, not a full directory tree._
