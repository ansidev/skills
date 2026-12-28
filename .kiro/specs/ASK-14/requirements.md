# Requirements: metadata-driven skill uninstall

## User story

- As a skills-repository maintainer, I want a Taskfile task that removes only
  explicitly declared agent-specific skill links, so outdated external skills
  can be uninstalled predictably without disrupting other installations.

## Acceptance criteria

1. WHEN install or uninstall runs, THEN the Taskfile SHALL use only the selected
   `configs/<environment>/skills.yaml` file as its source of repository/skill
   desired state.
2. WHEN a metadata record omits `installed` or sets it to true, THEN install
   tasks SHALL install it; WHEN it sets `installed: false`, THEN uninstall SHALL
   resolve each applicable agent directory through `SKILL_DIRS` and remove only
   that skill's installed link/path.
3. WHEN an uninstall metadata record contains `'*'`, THEN the Taskfile SHALL
   query installed universal skills and resolve only entries whose `sourceURL`
   exactly equals `https://github.com/<owner>/<repo>` for that record.
4. WHEN a selected skill is absent from uninstall metadata or wildcard
   resolution, THEN the uninstall task SHALL leave it unchanged.
5. WHEN the selected metadata file is empty, THEN the relevant task SHALL
   complete safely and clearly report that nothing is configured.
6. WHEN `SKILL_ENV` is supplied, THEN tasks SHALL select
   `configs/<environment>/skills.yaml`; otherwise they SHALL use the default
   environment.
7. WHEN the new task is introduced, THEN `install` and `install-parallel`
   SHALL retain their existing behavior.
8. WHEN the Taskfile is validated, THEN `task --dry uninstall` SHALL parse and
   expand successfully without invoking installation commands.

## Constraints

- Preserve comma-separated `AGENTS` filtering and load `SKILL_DIRS` from
  `configs/<environment>/skill-dirs.yaml`.
- Do not remove skills from the universal `$HOME/.agents/skills` directory.
- Missing agent-specific links are a harmless no-op.
- The task is configuration-only; repository conventions use Task dry-runs for
  its validation.
