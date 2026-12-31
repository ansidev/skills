# Technical Design: empirical-research-scope

## Overview

This change revises one existing guidance artifact, `skills/empirical-research/SKILL.md`, so research effort follows decision relevance and evidence availability. It serves agents deciding whether and how to research an ask.

### Goals

- Make applicability and skip/stop criteria clear.
- Preserve accurate evidence and uncertainty reporting.
- Require experiments only when they can inform a measurable decision using suitable real data and a feasible check.
- Keep applicable decision summaries concise and flexible.

### Non-Goals

- Changing `design-principles`, `project-goals`, or other skills.
- Adding tooling, dependencies, mandatory benchmarks, or a universal research report.

## Boundary Commitments

### This Spec Owns

- The user-facing instructions in `skills/empirical-research/SKILL.md` for applicability, evidence, experiments, and summary output.

### Out of Boundary

- Content or behavior of adjacent skills and project guidance.
- Research tooling or project-specific experiment execution.

### Allowed Dependencies

- Relevant project guidance and current primary sources when the ask depends on them.
- Available real data and checks when an experiment is useful and feasible.

### Revalidation Triggers

- The skill begins requiring new tools, external services, or project-wide policy changes.
- Applicability expands to routine tasks without a decision-relevant uncertainty.

## Architecture

### Existing Architecture Analysis

The target is a standalone Markdown skill with five numbered instruction sections. No code interface, runtime, or technical dependency is involved. Replace unconditional requirements with a short decision flow and conditional guidance in the same file.

### Architecture Pattern & Boundary Map

The existing skill remains the single entry point. Its instructions guide four decisions in order: whether research is warranted, what evidence is needed, whether an experiment is feasible, and how to summarize applicable findings. No separate component or interface is introduced.

## File Structure Plan

### Modified Files

- `skills/empirical-research/SKILL.md` — define applicability and skip/stop criteria, evidence labeling, experiment feasibility, and a concise flexible memo.

## Requirements Traceability

| Requirement | Design element |
|-------------|---------------|
| 1 | Applicability decision and explicit skip/stop guidance in the existing skill |
| 2 | Evidence, inference, unsupported-claim, and source freshness guidance in the existing skill |
| 3 | Experiment gate and limitation reporting in the existing skill |
| 4 | Conditional concise decision summary in the existing skill |

## Components and Interfaces

| Component | Intent | Requirements | Contract |
|-----------|--------|--------------|----------|
| Empirical research skill guidance | Guide whether and how to research an ask | 1, 2, 3, 4 | Markdown instructions |

## Testing Strategy

- Review the modified skill against each acceptance criterion and confirm routine work can skip research without producing a memo.
- Check that evidence, inference, unsupported claims, and experiment limitations are distinguishable in the instructions.
- Run existing repository checks that directly cover the edited skill, if any; do not add test infrastructure for a documentation-only change.

## Open Questions / Risks

- The project has no `.kiro/steering` files, so project-level product and technical constraints were unavailable. The issue and existing skill provide the applicable scope.
- Overly broad applicability wording could recreate mandatory research. Keep the material-decision condition explicit and give concrete routine-task skip examples.
