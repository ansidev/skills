# ansidev's skills

Agent skills used by ansidev.

## Manage skills

This repository uses `skill-manager-cli` with the root `config.yaml` as the
single source of truth for skill repositories, desired state, and agent skill
directories.

Install the CLI if needed, then apply the configured state:

```shellscript
skill-manager-cli apply
```

Preview planned changes without modifying files:

```shellscript
skill-manager-cli apply --dry-run
```

Apply without confirmation:

```shellscript
skill-manager-cli apply --yes
```

Install or remove a single repository's skill with the dedicated commands:

```shellscript
skill-manager-cli install --repo owner/repository --skill skill-name
skill-manager-cli uninstall --repo owner/repository --skill skill-name
```

For accepted agent values and directory mappings, see the `dirs` section of
`config.yaml`.

### Skill dependencies

Each local skill needs MCP servers, sibling skills, CLI tools, or a host runtime
before it can run; check [docs/skill-dependencies.md](./docs/skill-dependencies.md)
before invoking one.

## Skill desired state

Declare all skills in `config.yaml`. The `state` field is optional and defaults
to `installed`; set `state: uninstalled` to remove that skill's managed links.

```yaml
skills:
  - repo: owner/repository
    skills:
      - name: skill-name
        state: installed
      - name: another-skill
        state: uninstalled
```

`skill-manager-cli apply` installs skills whose state is `installed` and removes
skills whose state is `uninstalled`. Universal installations under
`$HOME/.agents/skills` are managed by the CLI according to the configured
provider and repository.

## Contact

Le Minh Tri [@ansidev](https://ansidev.xyz/about).

## License

[MIT](./LICENSE)

Copyright (c) 2026-present Le Minh Tri.