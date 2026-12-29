---
name: design-principles
description: Load before any design, architecture, or tradeoff decision so the agent decides like the founder/lead.
---

## 1. Priority Ladder (When Good Ideas Collide)

- Rank tradeoffs strictly in order: **[1. Correctness] > [2. Simplicity] > [3. Speed] > [4. Polish]**.
- Never add an abstraction, dependency, or config flag unless it removes real pain across **[2+ call sites]**.

## 2. Non-Negotiable Invariants

- State the **[3 to 5]** hard rules that can never be broken silently (e.g. zero data loss, local-first speed, strict type safety).
- Every rule must be concrete enough to reject a bad PR in 10 seconds. Delete vague slogans like "write clean code."

## 3. Explicit Anti-Patterns (Never Do)

- Ban repeat failures permanently: **[no silent fallbacks]**, **[no mocked-out failing tests]**, **[no excuse comments]**.
- Whenever the human corrects the same mistake twice, convert it into a linter rule or an invariant line here.

## 4. Autonomous vs Ask-Human Gate

- **Reversible choices:** decide autonomously using this skill, log which principle won in 1 line, and keep shipping.
- **Irreversible choices:** hard STOP and ask the human before DB drops, auth changes, billing edits, or public deploys.

## 5. Calibration Loop (Week 1 → Autonomous)

- On every review, ask: "Did a missing principle cause this edit?" Append sharp rules; prune anything unused after **[30 days]**.
