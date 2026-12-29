---
name: empirical-research
description: Research any new ask or feature idea against /design-principles and /project-goals, verified empirically with real data.
---

## 1. Ground Against Standing Skills First

- Read **/design-principles**, **/project-goals**, and installed repo skills BEFORE brainstorming or writing code.
- Immediately flag any conflict with an invariant, non-goal, or existing skill so the team avoids duplicated work.

## 2. Falsifiable Hypothesis

- Write 2 lines upfront: which subsystem metric should move by **[+X%]**, and what exact result proves the idea is NOT worth building.

## 3. Empirical Check (Zero Training-Data Guesses)

- Verify docs, APIs, prices, and libraries against **live primary sources** with exact URLs and dates checked.
- Run a tiny isolated spike, A/B eval, or benchmark on **[real repo data]** instead of debating theory in chat.
- Mark anything you could not directly measure or reproduce as **[UNVERIFIED]**. Never extrapolate vibes into facts.

## 4. Decision Memo Output (Max 6 Lines)

- Lead with verdict: **SHIP / REJECT / SPIKE MORE**, principle fit, measured delta vs baseline, and hidden risk or cost.

## 5. Close The Self-Improving Loop

- If a finding uncovers a new tradeoff or benchmark bar, propose a 1-line patch to **/design-principles** or **/project-goals**.
