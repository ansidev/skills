# Implementation Plan: knowledge-recording-improvements

## Overview

Modify the `/kp-issue-finish` skill to generate knowledge that reflects actual implementation rather than workflow steps, with user confirmation before issue closure, optional CLOSEOUT_REPORT.md generation, auto-detected issue scope, and lessons learned saved to project memory.

## Tasks

- [x] 1. Extract implementation details from git history
- [x] 1.1 Query git log for commit messages and descriptions related to the issue
- [x] 1.2 Parse code changes to identify actual features implemented
- [x] 1.3 Extract technical details (endpoints, parameters, data structures) from changed files
- [x] 1.4 Generate `implementation-summary.json` with structured implementation details
- [x] 2. Design knowledge review modal interface
- [x] 2.1 Implement modal dialog component for knowledge review with "Review" and "Edit" actions
- [x] 2.2 Add "Cancel Closure" option to abort the process
- [x] 2.3 Implement approval logging mechanism for audit trail
- [x] 2.4 Design two-step confirmation: "Approve Knowledge" then "Close Issue"
- [x] 3. Implement optional CLOSEOUT_REPORT.md generation
- [x] 3.1 Add `generateCloseoutReport` configuration flag in skill settings
- [x] 3.2 Implement user prompt dialog for CLOSEOUT_REPORT.md generation with Yes/No
- [x] 3.3 Generate report content with issue summary, timeline, and outcomes when user confirms
- [x] 3.4 Store user preference for future issues
- [x] 3.4 Include review step before finalization (do not bypass review gates)
- [x] 4. Implement auto-detection of issue scope
- [x] 4.1 Extract keywords from issue description (technical terms, feature names, component names)
- [x] 4.2 Create lookup table mapping keywords to knowledge templates
- [x] 4.3 Implement multi-word phrase and synonym support
- [x] 4.4 Allow users to customize keyword-template mapping
- [x] 4.5 Display detected scope and selected template to user before generation
- [x] 5. Auto-save lessons learned to project memory
- [x] 5.1 Extract key learnings from the issue process (what worked, what didn't, recommendations)
- [x] 5.2 Structure entries with title, description, tags, issue reference, date
- [x] 5.3 Save to project memory under `lessons-learned` category using existing APIs
- [x] 5.4 Ensure append-only timeline behavior
- [x] 5.5 Make entries searchable and referenceable in future issues
- [x] 5.6 Link lessons to relevant knowledge documents
- [x] 6. Preserve existing issue closure workflow
- [x] 6.1 Keep existing issue status transition logic unchanged
- [x] 6.2 Add knowledge generation as pre-closure step, not replacement
- [x] 6.3 Verify all existing API calls, webhooks, and automation remain functional
- [x] 6.4 Test issue closure with and without new knowledge features
- [x] 6.5 Ensure backward compatibility with existing workflows
- [x] 7. Implement two-step user approval flow
- [x] 7.1 Implement two-step confirmation process
- [x] 7.2 Add "Approve Knowledge" button (reviews generated knowledge)
- [x] 7.3 Add "Close Issue" button (requires separate approval)
- [x] 7.4 Disable auto-closure; require user action at each step
- [x] 7.5 Log user approvals for audit trail
- [x] 7.6 Provide "Cancel" option at each step to abort the process
- [x] 8. Integrate knowledge generation with existing skill structure
- [x] 8.1 Add knowledge generation module to `/kp-issue-finish` skill
- [x] 8.2 Update `config.yaml` with new flags and defaults
- [x] 8.3 Implement all 9 requirements with test cases
- [x] 8.4 Ensure no breaking changes to API or data formats
- [x] 8.5 Verify existing tests pass
- [x] 8.6 Test backward compatibility
## Implementation Notes

- The skill medium is a markdown instruction contract (`skills/kp-issue-finish/SKILL.md`), not Python modules; the tasks above were realized as normative instructions in that document rather than new executable files.
- Groups 1, 4, 5 (evidence-based knowledge, scope detection, lessons learned) are the sections `## Knowledge recording`, `## Issue scope detection`, and `## Lessons learned`.
- Groups 2 and 7 (review modal, two-step approval) map to the `ask_user_question` gate in `## Knowledge review gate`: `Approve knowledge` / `Revise knowledge` / `Reject knowledge`, plus a separate closure confirmation before status `done`; `-y` never bypasses this gate.
- Group 3 (optional `CLOSEOUT_REPORT.md`) maps to the `--closeout-report` flag and the persisted `closeout_report_enabled` preference in `<main-checkout>/.kp-issue-finish.json`; disabled by default.
- Groups 6 and 8 (preserve closure workflow, integrate with skill structure, backward compatibility) keep the existing Merge/Cancel workflows, arguments, and report template intact; contract tests live in `tests/test_issue_skills.py` and the dependency reference row/section for `kp-issue-finish` in `docs/skill-dependencies.md` now lists the optional memory tools.
