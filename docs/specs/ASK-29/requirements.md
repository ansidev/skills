# ASK-29 — Requirements

Source: Kanpal issue ASK-29. Format: EARS.

## User story

As an operator using the `kp-issue-new` skill, I need the post-creation exit gate
to describe accurately what each answer triggers, so that choosing the planning
path never reads as consent to write code.

## Requirements

### 1. Exit-gate option label

1.1 WHEN the Post-Creation Exit Gate is presented after issue creation, the `kp-issue-new` skill SHALL offer exactly two choices labeled `"Start planning"` and `"Not now"`, used in one `radio` question with `allowOther` set to `false` and no `default`.

1.2 WHEN the Post-Creation Exit Gate is presented, the skill instructions SHALL describe `"Start planning"` as starting planning via `kp-issue-plan <issue-key>`, with the specification prepared in the isolated worktree, and SHALL state that `kp-issue-start <issue-key>` implements only after the user approves the specification.

1.3 The `kp-issue-new` skill text SHALL NOT contain the phrase `"Start implementation"` anywhere, in step 10 or in the step 11 branch.

1.4 The exit gate SHALL continue to reject ordinary prose follow-ups and SHALL treat any non-structured or unsuccessful question result as non-consent.

### 2. Routing unchanged

2.1 WHEN the user explicitly selects `"Start planning"` through the structured `ask_user_question` answer, the skill SHALL invoke `kp-issue-plan <issue-key>` only and SHALL NOT invoke `kp-issue-start`.

2.2 IF the outcome is anything other than an explicit `"Start planning"` selection, including `"Not now"`, a decline, a blank, unanswered, invalid, or failed question, THEN the skill SHALL leave the issue unchanged and SHALL NOT start a worktree, invoke planning or implementation, or call a host binary.

2.3 The `"Not now"` branch and the draft-confirmation options SHALL remain unchanged.

### 3. Consistent references

3.1 The regression test for the `kp-issue-new` post-creation exit gate SHALL assert the `"Start planning"` label and SHALL assert that `"Start implementation"` no longer appears as an option label, and the full Python test suite SHALL pass.

3.2 The skill dependency documentation entry for `kp-issue-plan` SHALL refer to the `"Start planning"` path consistently with the skill.

### 4. Scope boundaries

4.1 The change SHALL NOT alter what selecting the option invokes, the worktree or host-runtime behavior, or the option order and structure beyond the label and its description.

4.2 Historical specification artifacts under `docs/specs/ASK-15/` SHALL remain unchanged.

4.3 WHERE the installed copy of `kp-issue-new` is managed from this repository through `config.yaml`, the installed copy SHALL match the repository file after `skill-manager-cli apply`.

## Constraints and edge cases

- Issue text names `skills/docs/skill-dependencies.md`; the actual repository path is `docs/skill-dependencies.md`.
- Frontmatter and Markdown style of the skill files must be preserved.
