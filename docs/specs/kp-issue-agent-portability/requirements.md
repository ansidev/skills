# Requirements Document

## Introduction
Users and agents need to invoke the `kp-issue` family through the skill mechanism supported by their agent and receive consistent, structured confirmation prompts. The current entrypoint implies a single slash syntax, command workflows vary in how they describe confirmations, and `finish` lacks the requested short aliases.

## Boundary Context
- **In scope**: Supported invocation conventions; instructions to load skills through agent mechanisms rather than shell commands; the five configured legacy command redirects; confirmation-question shape; finish `-i`/`-b` aliases; repository contract checks.
- **Out of scope**: Host-runtime or Kanpal behavior changes, new command behavior, and changes to the existing issue lifecycle.
- **Adjacent expectations**: Preserve command routing and finish auto-approval semantics. The portable confirmation contract supersedes the prior two-choice/Other-disabled wording for the `new` post-creation gate; that gate's behavior and contract test must be updated consistently. Configured legacy names remain thin redirects to the common dispatcher and forward remaining tokens unchanged.

## Requirements

### Requirement 1: Agent invocation and skill loading
**Objective:** As a user or agent, I want the skill to name the invocation form for my agent, so that I can start the requested command reliably.

#### Acceptance Criteria
1.1 When the `kp-issue` skill metadata or entry instructions describe invocation, the skill shall document Codex `$kp-issue`, OpenCode `@kp-issue`, common `/kp-issue`, and Pi/omp `/skill:kp-issue` conventions without implying that one form works everywhere.
1.2 When an agent invokes a `kp-issue` command, the instructions shall tell it to use that agent's skill-loading mechanism and shall explicitly prohibit trying to execute a skill name as a shell command.
1.3 When a command is routed by the common entrypoint, the dispatcher shall continue forwarding all remaining input tokens unchanged to the existing command workflow.
1.4 When any configured legacy `kp-issue-*` command skill is invoked, the repository shall provide a thin compatibility entrypoint that delegates to the corresponding common `kp-issue` command and forwards remaining input tokens unchanged.

### Requirement 2: Portable confirmation questions
**Objective:** As a user reviewing a consequential issue-workflow decision, I want a predictable multiple-choice question, so that I can understand and answer it in any supported agent.

#### Acceptance Criteria
2.1 When a command workflow requires user confirmation, its instructions shall direct the agent to use its `ask_user_question` tool.
2.2 When a confirmation question offers choices, the instructions shall require one multiple-choice question, place the recommended option first, and make that option's description begin with `Recommended:` followed by a reason.
2.3 When a confirmation question is presented, the choices shall include an Other option that permits a user-provided answer.
2.4 When the finish workflow is in `AUTO_YES` mode with all required inputs, the existing documented prompt-skipping and recorded pre-approval behavior shall remain intact.

### Requirement 3: Finish short aliases
**Objective:** As an operator, I want short aliases for the finish issue and base arguments, so that I can provide the same inputs more compactly.

#### Acceptance Criteria
3.1 When `finish` parses the issue argument, it shall accept `-i` as equivalent to `--issue` and use the following value as the issue key.
3.2 When `finish` parses the base argument, it shall accept `-b` as equivalent to `--base` and use the following value as the base branch.
3.3 When long and short finish arguments are supplied in any supported order, flag values shall not be mistaken for other flags, and `--cancel` shall continue to make the base branch optional.

### Requirement 4: Guidance consistency checks
**Objective:** As a maintainer, I want automated checks for the portable skill contract, so that later edits do not silently remove invocation guidance, confirmation requirements, or aliases.

#### Acceptance Criteria
4.1 When the repository's issue-skill contract checks run, they shall verify each documented agent invocation convention and the instruction to use skill mechanisms instead of shell execution.
4.2 When the repository's issue-skill contract checks run, they shall cover every workflow confirmation gate for `ask_user_question`, multiple-choice shape, recommended-option ordering/description, and an Other option, accounting for finish auto-approval.
4.3 When the repository's issue-skill contract checks run, they shall verify `-i`/`--issue` and `-b`/`--base` aliases and preserve existing command-routing coverage.
4.4 When the repository's skill-inventory checks run, they shall verify that every configured legacy `kp-issue-*` entrypoint exists as a thin redirect and that the dependency guide matches the installed local skill inventory.
