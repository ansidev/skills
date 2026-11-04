# Tasks: metadata-driven skill desired state

- [x] 1. Define environment-specific skill desired-state metadata.
  - Add `configs/<environment>/skills.yaml` files with `{ repo, skills,
    installed? }` records and select one through `SKILL_ENV`.
  - Parse it through Task's native `fromYaml` support and emit a safe no-op when
    the selected file is empty.
  - _Requirements: 1, 5, 6_

- [x] 2. Apply desired state through existing install and unlink paths.
  - Treat omitted `installed` as true; route false records only to unlinking.
  - Resolve `'*'` entries from `gh skill list` by exact repository `sourceURL`,
    then split each resolved or named skill path consistently with existing
    link tasks.
  - Remove only the corresponding `SKILL_DIRS` child for false records.
  - _Requirements: 1, 2, 3, 4_

- [x] 3. Validate configuration behavior.
  - Run default and testing uninstall validation plus `task --dry install`.
  - Inspect the Taskfile diff and task output for scope.
  - _Requirements: 5, 7, 8_

- [ ] 4. Deliver the issue work.
  - Stage only Taskfile, metadata configuration, documentation, and ASK-14
    specification files; commit locally and transition the Kanpal issue to
    `in-review`.
