# Copilot instructions

## Repository purpose and architecture

This repository is a curated collection of agent skills. Each local skill lives
under `skills/<skill-name>/SKILL.md` and is managed through `skill-manager-cli`
using the root `config.yaml`.

`config.yaml` is the automation entry point:

- `dirs` maps agent identifiers to their user-level skill directories.
- `skills` declares external and local repositories, selected skill names, and
  desired state (`installed` or `uninstalled`).
- `skill-manager-cli apply` installs or removes skills according to that
  configuration.

The repository intentionally keeps public/external skills out of version
control through `.gitignore`; only the local skills maintained here should be
edited directly. Skills imported from other repositories are installed by
`skill-manager-cli` according to `config.yaml`.

## Commands

Common workflows:

```sh
# Preview planned changes without modifying files
skill-manager-cli apply --dry-run

# Apply the configured skill state
skill-manager-cli apply

# Apply without confirmation
skill-manager-cli apply --yes

# Install one skill from a repository
skill-manager-cli install --repo owner/repository --skill skill-name

# Remove one managed skill
skill-manager-cli uninstall --repo owner/repository --skill skill-name
```

Run Python tests with:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

## Repository-specific conventions

- Keep each skill self-contained in `skills/<name>/SKILL.md` with YAML
  frontmatter followed by Markdown instructions. Preserve the existing
  frontmatter keys and naming style when editing a skill.
- Treat `config.yaml` as the canonical automation configuration. Add or change
  installation behavior there rather than introducing parallel shell scripts or
  Make targets.
- Keep universal skill installation separate from agent-specific linking:
  `skill-manager-cli` manages both according to `config.yaml`.
- Preserve the distinction between wildcard repository entries (`name: '*'`)
  and explicitly selected skill names.
- Keep generated skill directories, temporary test artifacts, and macOS
  `.DS_Store` files untracked according to `.gitignore`.