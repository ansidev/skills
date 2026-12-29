---
name: project-goals
description: Defines how to use documented project outcomes and scorecards, handle unavailable measurements, and choose task verification proportional to changed behavior and risk.
---

## Use documented project context

- Find the relevant project goals, subsystem scorecards, targets, evals, commands, user flows, or autonomy policies in the repository's authoritative project context. Use only values that are documented there, and identify the source when reporting or applying them.
- Do not fill gaps with assumed project facts. If a value is not documented or cannot be verified, say so. Mark any unverified example as **illustrative**, not as a project goal or configured check.
- Do not treat examples in this skill as repository facts or instructions to configure a project.

## Keep scorecards and task checks distinct

- Project or subsystem scorecards describe ongoing outcomes and how the project measures them over time. Apply documented scorecards when relevant; a task does not need to define or pass every scorecard.
- Task verification provides evidence that a particular change meets its expected behavior and avoids relevant regressions. Choose checks for the changed behavior and the callers and failure paths it can affect.

## Handle unavailable measurements

- When no relevant metric or eval is documented or configured, state that the measurement is unavailable. Do not invent a target, pass bar, or command.
- Still verify the task with other available evidence suited to the change, such as focused automated checks or observable manual review. Explain what the evidence covers and any relevant limitation.

## Scale verification to scope and risk

- For a limited, low-risk change, focused checks that directly cover the changed behavior and relevant callers or failure paths can be sufficient.
- For broader-impact or higher-risk changes, add checks for affected integrations, likely regressions, and operational effects relevant to that risk.
- Base the verification scope on the behavior changed, affected callers and failure paths, scope, and risk. Do not impose a fixed effort percentage or an unsupported universal numeric pass bar.
