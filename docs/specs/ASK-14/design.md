# Design: metadata-driven skill uninstall

## Overview

Add an `uninstall` Taskfile entry point that reads an environment-selected
YAML desired-state file, `configs/<environment>/skills.yaml`. Each record has the
same `repo` and `skills` shape as `SKILLS_METADATA`. Named skills are delegated
to a reusable `unlink-one-skill-from-many-agents` task. A `'*'` entry queries
installed universal skills with `gh skill list`, exact-matches the record's
canonical GitHub `sourceURL`, and delegates only its resolved names.

## Architecture

```
install / uninstall (SKILL_ENV, default: default)
  └─ configs/<environment>/skills.yaml record
       └─ uninstall-skills-from-repo
            └─ unlink-one-skill-from-many-agents
                 └─ SKILL_DIRS[agent]/skill-name
```

For named entries, `repo` is retained for a metadata shape consistent with
installation. For `'*'`, it is the source selector: only universal skills whose
`sourceURL` exactly equals `https://github.com/<repo>` are eligible. The
installation task graph remains unchanged.

## Components and interfaces

| Component | Responsibility |
| --- | --- |
| `configs/<environment>/skills.yaml` | Declares `{ repo, skills, installed? }` desired-state records. `default` is the default environment; testing starts empty. |
| `configs/<environment>/skill-dirs.yaml` | Declares the agent-to-directory `SKILL_DIRS` map used for linking and unlinking in that environment. |
| `SKILL_ENV` | Chooses the skills metadata environment directory. |
| `uninstall` | Parses the selected JSON metadata, prints a no-op message when empty, and reports completion. |
| `uninstall-selected-skills-from-repo` | Splits a metadata record's named `skills` list and delegates each skill. |
| `unlink-one-skill-from-many-agents` | Derives the basename and removes only that path from every selected `SKILL_DIRS` directory. |

## Data model

```yaml
- repo: owner/repository
  installed: false
  skills:
    - path/to/skill
```

A named skill is removed directly. `'*'` is supported as a repository-scoped
selector: it resolves installed universal skill names through `gh skill list`
and exact `sourceURL` matching before unlinking. Other shell patterns (`?` and
`[`) remain unsupported.

## Error handling

- An empty selected metadata file prints an explicit no-op message and exits normally.
- A missing or invalid selected metadata file fails before any unlink operation.
- A missing skill path is ignored through `rm -rf` on the single resolved path.
- An unknown agent uses the existing empty `SKILL_DIRS` behavior and never
  broadens deletion beyond a configured directory.

## Testing strategy

Use `task --dry uninstall` to validate Taskfile parsing and task expansion;
run the existing install dry-run to demonstrate the installation graph is still
valid. For wildcard resolution, run `task uninstall AGENTS=unknown`: it invokes
real `gh` discovery but cannot remove a configured agent path. Inspect the
resulting names to confirm they share the record's exact `sourceURL`.

## Decision

Use one environment-selected YAML desired-state file plus dedicated install and unlink child tasks.

- Task CLI inputs remain scalar, while Task's native `fromYaml` parser preserves
  structured repository and skill records without fragile YAML-string overrides
  or an additional YAML parser dependency.
- `SKILL_ENV` provides a simple default/testing switch.
- The unlink task centralizes YAML-configured agent-directory resolution with `SKILL_DIRS` and
  keeps removal narrow without touching universal installations.
