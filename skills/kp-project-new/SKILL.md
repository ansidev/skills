---
name: kp-project-new
description: Use this skill whenever the user wants to create a new project in Kanpal. This includes requests to "create a project", "start a new project", "set up a new project", or any mention of creating a new Kanpal project.
license: MIT
---

# Kanpal Project Creation

This skill enables the creation of new projects in the Kanpal tracking system.

## Rules

1. MUST use available tools from `kanpal` MCP.
2. Respond to the user in English only, regardless of the language the user writes in.
3. ONLY create the project. NEVER delete, rename, or modify any existing project, and NEVER create issues, teams, or labels unless the user explicitly asks.
4. Do not assume a value for any missing required input. Missing or invalid information MUST be collected from the user through the `ask_user_question` tool.

## Inputs

Invocation form: `kp-project-new -n/--name <project_name> -p/--prefix <project_prefix> -t/--team <team>`

Required inputs (all of them, no defaults):

1. `project_name` — name of the new project (`-n` / `--name`).
2. `project_prefix` — short prefix code of the new project (`-p` / `--prefix`).
3. `team` — owning team, given as team name, team prefix, or team ID (`-t` / `--team`).

## Workflow

1. Read the user prompt and the invocation arguments. Extract `project_name`, `project_prefix`, and `team`.
2. If any required input is missing, ask the user for ONLY the missing items using the `ask_user_question` tool. Do not proceed until every required input has an explicit user-provided value.
3. Resolve `team` to a concrete team ID:
   1. If `team` looks like a team ID, call tool `kanpal_get_team` with parameter `{"id": "<team>"}`. If it resolves, use its returned `id`.
   2. Otherwise, call tool `kanpal_list_teams` (no parameters) and match `team` case-insensitively against each team's `name` and `prefix`. A unique match yields the team ID.
   3. If `team` does not resolve to any existing team (or matches ambiguously), call `kanpal_list_teams` and present the available teams (name, prefix, ID) to the user via `ask_user_question`, asking for the correct team. NEVER guess or invent a team ID. Repeat until the user provides a team that resolves.
4. Once `project_name`, `project_prefix`, and a resolved `team_id` are all available, create the project by using tool `kanpal_create_project` with parameters `{"name": "<project_name>", "prefix": "<project_prefix>", "team_id": "<team-id>"}`. Do not pass optional fields (description, color) unless the user supplied them.
5. **Confirm and Report**: Once the tool returns a successful response, extract the resulting project fields and report them clearly to the user, including the project ID, name, prefix, and the owning team (name and ID). Example response: "The project `<name>` (prefix `<prefix>`) has been created with ID `<id>`, owned by team `<team-name>` (`<team-id>`)."
6. If project creation fails (for example, a duplicate name or prefix, or a rejected team), surface the failure message to the user and do not claim that a project was created. Fix the cause (typically by re-asking the user via `ask_user_question`) before retrying.
