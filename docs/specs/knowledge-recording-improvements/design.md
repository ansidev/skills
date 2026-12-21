# Design Document: Knowledge Recording Improvements

## Overview
This design specifies the modifications to the `/kp-issue-finish` skill to improve knowledge recording quality, add user review gates, and enable configurable report generation.

## Approach Decision
- **Chosen**: Five related improvements implemented as a single spec with interdependent phases
- **Why**: All five improvements (knowledge rewrite, review gate, configurable report, scope detection, memory integration) are domain-specific to the knowledge recording workflow and share context (issue description, git diff, project memory). Implementing them as a single spec ensures consistent user experience and avoids fragmentation of the review process.
- **Rejected alternatives**: Implementing each improvement as a separate spec would create unnecessary overhead for related workflow changes and fragment the user approval sequence.

## Requirements Traceability
- Req 1 (Knowledge Reflects Implementation): Knowledge generation code modified to analyze git diff + issue scope
- Req 2 (Post-Finish Review): User confirmation step added before issue status transition
- Req 3 (Configurable Report): Configuration flag added for CLOSEOUT_REPORT.md generation
- Req 4 (Scope Auto-Detection): Keyword analysis module added to template selection
- Req 5 (Lessons Learned): Project memory integration added to issue closure workflow

## Boundary Commitments

### In Scope
- Knowledge generation content analysis and rewrite
- User review prompt before issue status transition
- CLOSEOUT_REPORT.md generation configuration option
- Issue description keyword analysis and template selection
- Project memory integration for lessons learned storage

### Out of Scope
- Core issue tracking database operations
- Repository git operations beyond diff analysis
- Language or framework choices for the skill implementation
- Internal component structure or architecture ownership
- Technology stack decisions for skill development
- Other skill modifications beyond `/kp-issue-finish`

### Boundary Candidates
- Knowledge content vs. workflow description boundary
- Automatic vs. manual report generation boundary
- Generic template vs. issue-specific template boundary
- Knowledge generation vs. knowledge review boundary
- Project memory storage vs. issue-specific knowledge boundary

### Out of Boundary
- Technology stack for skill implementation
- Repository structure modifications beyond knowledge files
- Changes to issue status logic beyond knowledge review gate
- Other skill's internal implementations

## File Structure Plan

### Files to Modify in `/kp-issue-finish` Skill

1. **`knowledge_gen.py`** (or equivalent):
   - Rewrite knowledge generation to analyze git diff and issue scope
   - Replace generic template usage with issue-specific template selection
   - Add configuration option for CLOSEOUT_REPORT.md generation
   - Integrate project memory save step after issue closure

2. **`review_gate.py`** (or equivalent):
   - Add user confirmation step after knowledge generation
   - Prompt user to accept, revise, or reject generated knowledge
   - Block issue status transition until user confirms

3. **`config.py`** (or equivalent):
   - Add configuration flag/option for CLOSEOUT_REPORT.md generation
   - Provide sensible default
   - Read/write configuration from skill config file

4. **`scope_detect.py`** (or equivalent):
   - Implement keyword analysis from issue description
   - Map keywords to appropriate knowledge templates
   - Fall back to generic template with user review flag

5. **`memory_integration.py`** (or equivalent):
   - Extract key lessons learned from issue discussion and implementation
   - Save to project memory store associated with issue key/topic
   - Enable future issue referencing of saved lessons

### Interface Changes

- **New configuration option**: `closeout_report_enabled` (boolean, default: true)
- **New review step**: Prompt after knowledge generation with options: "Accept", "Revise", "Reject"
- **New knowledge content**: Git diff summary + implementation highlights
- **New memory entry**: Lessons learned saved on issue closure

### Integration Points

- **/kp-issue-start**: Provides issue description and context for knowledge generation
- **/kp-issue-plan**: Planning workflow; no direct integration needed
- **Project memory**: Stores lessons learned; integration via memory API
- **/kp-issue-finish**: Primary modification target (all changes)

## Design Principles Applied

- **Type Safety**: Configuration types validated; boolean flags for options; string enums for template names
- **Requirements Traceability IDs**: All design decisions traceable to requirements Req 1-5
- **Visual Communication**: Boundary commitments explicitly diagrammed above
- **Formal Tone**: Design language professional and precise
- **Testing Strategy**: Each design change should have corresponding test verifying the behavior (not included in this design document)

## Risks and Mitigation

| Risk | Mitigation |
|------|--------|
| Knowledge generation misses implementation details | Add user revision step; user can manually supplement |
| Review gate slows issue closure | Make review prompt dismissable after first occurrence; cache user preference |
| Scope detection misses relevant keywords | Provide manual template selection fallback; user can override |
| Project memory integration fails | Graceful fallback; log error but don't block issue closure |
| CLOSEOUT_REPORT.md configuration confusion | Clear default; documentation and inline help |

## Synthesis Outcomes

- **Build vs Adopt**: All five improvements are modifications to existing `/kp-issue-finish` skill; no new external dependencies needed
- **Simplifications**: Single spec covering all related improvements avoids fragmentation; user review gate is optional after first use
- **Pattern Evaluation**: Follow existing skill modification patterns; no new architecture patterns introduced