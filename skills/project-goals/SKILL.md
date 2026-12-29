---
name: project-goals
description: Defines measurable project outcomes, subsystem pass bars, and eval checks required before any task is marked done.
---

## 1. North-Star Outcome

- Primary goal: **[1 concrete user or revenue outcome]** measured by **[exact metric + target]**.
- Explicit non-goals for this quarter: **[list 3 tempting side quests to reject immediately]**.

## 2. Subsystem Scorecards (Measure Every Layer)

| Subsystem | Target Metric | Pass Bar | Eval Command |
|---|---|---|---|
| **[Core API]** | p95 latency / errors | <120ms · 0% 5xx | `npm run test:api` |
| **[UI / UX]** | Visual & mobile QA | 0 clip · 60fps | `playwright verify` |
| **[Agent / AI]** | Task eval pass rate | >=95% pass | `npm run evals` |
| **[Cost]** | Token / infra burn | <$X / 1K runs | `cost-audit script` |

## 3. Observable Done Contract

- Never claim "done" or "should work" without raw proof: passing test logs, before/after benchmarks, or live screenshots.
- Spend **70% of effort verifying** against these scorecards, not just generating fresh code.

## 4. Zero-Regression Gate

- Reject any edit that improves one subsystem while silently breaking another (e.g. faster speed that drops eval pass rate).

## 5. Autonomy Unlock Threshold

- Stay human-in-the-loop while calibrating metrics. Once automated evals cover **[top 10 user flows]** cleanly, run unattended.
