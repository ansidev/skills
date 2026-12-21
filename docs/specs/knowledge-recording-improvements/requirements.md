# Requirements Document

## Project Description (Input)
The /kp-issue-finish skill auto-generates knowledge documents that reflect workflow steps rather than actual implementation. Knowledge is written without user review, uses generic templates instead of issue-specific content, creates CLOSEOUT_REPORT.md independently, and doesn't save lessons learned to project memory.

## Core Requirements

### Req 1: Knowledge Reflects Implementation
When an issue is closed, the knowledge document shall reflect what the issue actually accomplished, not workflow steps.

- When the user closes an issue with knowledge generation, the knowledge document shall describe the actual changes made, not the merge/rebase workflow steps.
- The knowledge document shall include a summary of the git diff and implementation details relevant to the issue.
- The knowledge document shall not describe generic skill workflows unless they are directly relevant to the issue's implementation.

### Req 2: Post-Finish Knowledge Review
Before the issue status updates to closed, the user shall review the generated knowledge document.

- When knowledge generation completes, the system shall prompt the user to review the knowledge document before allowing issue status transition.
- The user shall be able to accept, revise, or reject the generated knowledge.
- Issue status shall not update to closed until the user confirms the knowledge is acceptable or has been revised.

### Req 3: Configurable CLOSEOUT_REPORT.md
CLOSEOUT_REPORT.md generation shall be optional and configurable, not automatic or independent.

- The skill shall provide a configuration flag or option to enable/disable CLOSEOUT_REPORT.md generation.
- When CLOSEOUT_REPORT.md generation is disabled, the skill shall not create the file.
- The default state shall be configurable, with a sensible default that respects existing workflows.

### Req 4: Issue Scope Auto-Detection
The skill shall auto-detect issue description keywords and map to appropriate knowledge templates, not use generic templates.

- When generating knowledge, the skill shall analyze the issue description for keywords related to the implementation domain.
- Based on the keyword analysis, the skill shall select or generate a relevant knowledge template.
- If no matching template is found, the skill shall fall back to a generic template but flag this for user review.

### Req 5: Lessons Learned Saved to Project Memory
After issue closure, incident learnings shall be saved to project memory for future reference.

- When an issue is closed, the skill shall extract key lessons learned from the issue discussion and implementation.
- These lessons shall be saved to the project memory store, associated with the issue key or topic.
- Future issues with similar keywords or domains shall be able to reference these saved lessons.

## Boundary Statements

### In Scope
- Knowledge generation content and quality
- User review mechanism before issue closure
- CLOSEOUT_REPORT.md generation optionality
- Issue scope keyword analysis and template selection
- Project memory integration for lessons learned

### Out of Scope
- Core issue tracking functionality
- Repository git operations beyond diff analysis
- Language or framework choices for the skill implementation
- Internal component structure or architecture ownership
- Technology stack decisions for skill development

## Adjacent Expectations
- /kp-issue-start skill: provides issue context and description
- /kp-issue-plan skill: planning workflow for issue specification
- Project memory system: stores lessons learned for future issues
- /kp-issue-finish skill: primary target for modifications (existing knowledge generation code)