# ansidev's skills

## Scope

When creating, updating, reading, or deleting skills in this repository, always narrow the scope to this repository first: edit files under `skills/<skill-name>/` (and related repo paths such as `config.yaml`) rather than global skill directories like `~/.pi/agent/skills/`, `~/.agents/skills/`, or agent-specific skill directories.

## Layout

- `skills/<skill-name>/SKILL.md` — each local skill, self-contained with YAML frontmatter followed by Markdown instructions.
- `skills/kp-issue/lib` and `skills/kp-issue/scripts` — single shared host-runtime adapter (`host-runtime`, `host-runtime.sh`, `workspace-id-for-path.sh`) and shared scripts (`script.sh`, `zx-import.sh`) for the `kp-issue-*` skill family, owned by the `kp-issue` skill. Sibling `kp-issue-*` skills reference this bundle at `<skill-directory>/../kp-issue/{lib,scripts}/...`, so `kp-issue` must be co-installed alongside them (see `docs/host-runtime.md`).
- `config.yaml` — canonical skill-manager-cli configuration (agent skill directories and desired skill state). Authoritative source of truth for workflows.
- `tests/` — Python test support for repository helpers.
- `hooks/`, `docs/` — agent hooks and specs/host-runtime documentation.
- `docs/skill-dependencies.md` — what each local skill needs before it can run (prerequisite matrix, shared setup, known gaps, troubleshooting).
- `.github/copilot-instructions.md` — detailed repository architecture and conventions.

## Commands

- `skill-manager-cli apply` — apply the configured skill state.
- `skill-manager-cli apply --dry-run` — preview planned changes without modifying files.
- `skill-manager-cli apply --yes` — apply without confirmation.
- `python3 -m unittest discover -s tests -p 'test_*.py'` — run Python tests.

## Conventions

- Treat `config.yaml` as canonical automation; change installation behavior there, not parallel scripts.
- Preserve existing skill frontmatter keys and naming style.
- Keep universal (`$HOME/.agents/skills`) install separate from agent-specific linking.
- Keep `.DS_Store`, temp artifacts, and generated skill dirs untracked per `.gitignore`.
- No build or lint command defined; use `skill-manager-cli apply --dry-run` for configuration validation.