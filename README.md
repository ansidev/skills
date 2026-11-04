# ansidev's skills

Agent skills used by ansidev.

## Install

Run

```shellscript
task -s install-parallel
```

or

```shellscript
task -s install
```

For more detailed information, please run `task -l` for available commands.

The script uses `gh skill install` to install agent skills.

For accepted agent values, please check [gh skill install](https://cli.github.com/manual/gh_skill_install).

## Skill desired state

Declare all external skills in `configs/<environment>/skills.yaml`. The
`installed` field is optional and defaults to `true`: those records are handled
by `task install` and `task install-parallel`. Set `installed: false` to remove
only that record's agent-specific links with `task uninstall`. Universal
installations under `$HOME/.agents/skills` are unchanged.

```yaml
- repo: owner/repository
  skills:
    - path/to/skill
- repo: obra/superpowers
  installed: false
  skills:
    - '*'
```

A `'*'` entry resolves installed universal skills whose `sourceURL` is exactly
`https://github.com/<owner>/<repo>`, then applies the record's desired state to
only those resolved names. Wildcard resolution requires `gh` and `jq`.

The `default` environment is used when `SKILL_ENV` is omitted:

```shellscript
task -s install
task -s uninstall
```

Select a different environment with `SKILL_ENV`:

```shellscript
task -s uninstall SKILL_ENV=testing
```

That command reads `configs/testing/skills.yaml`; the default environment reads
`configs/default/skills.yaml`. Each environment also has a
`configs/<environment>/skill-dirs.yaml` file that declares its agent-specific
skill directories. A testing file containing `[]` is a safe no-op. Use
`AGENTS=pi,codex` to restrict agent-specific link changes.

### Uninstall fixture

The testing environment maps `dummy` to `$HOME/.config/dummy/skills`. The
`skills-install-test.yaml` and `skills-uninstall-test.yaml` fixtures support an
isolated unlink check: establish the two fixture links, run `uninstall` with
the install fixture to confirm they remain, then run it with the uninstall
fixture with `AGENTS=dummy` to remove only `open-knowledge`.

Run all repository validation, including this fixture, with:

```shellscript
task test
```

## Contact

Le Minh Tri [@ansidev](https://ansidev.xyz/about).

## License

[MIT](./LICENSE)

Copyright (c) 2026-present Le Minh Tri.
