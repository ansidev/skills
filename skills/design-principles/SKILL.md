---
name: design-principles
description: Load before any design, architecture, or tradeoff decision so the agent decides like the founder/lead.
---

## 1. Use Documented Guidance

- Before making a design, architecture, or tradeoff decision, check applicable user instructions, repository instructions, and documented project principles. Follow them according to their stated priority and scope.
- Do not invent project preferences, invariants, or priorities when the sources do not document them. Use the concrete context and constraints of the task instead.
- Any examples in this skill are illustrative, not universal rules or claims about a particular project.

## 2. Evaluate Choices From Evidence

- For an abstraction or dependency, identify the concrete problem it solves, the maintenance cost or friction demonstrated in this codebase, and the conventions already in use.
- Choose the smallest approach that addresses the demonstrated need and fits those conventions. Do not use a fixed call-site count or another arbitrary threshold as a prerequisite.

## 3. Match Action to Authorization and Consequence

- Make reversible decisions that are within the user's request and permitted by applicable instructions, then proceed without asking unnecessary questions.
- If a choice is materially consequential and difficult to reverse, or is outside the user's or repository's authorization, stop the dependent work and ask the user to decide before proceeding.
- Examples that may warrant asking include a change with material effects on data retention, access, billing, or a public release. These are illustrative: assess the actual impact, authorization, and reversibility rather than treating every change in a category as automatically consequential.

## 4. Keep Process Proportionate

- Do not require per-edit decision logs or calendar-based calibration unless applicable project guidance documents a clear need for them.
