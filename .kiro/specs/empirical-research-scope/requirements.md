# Requirements Document

## Introduction

This specification narrows the `empirical-research` skill to work where uncertain tradeoffs or external facts could materially change a decision. It defines when to research, how to communicate evidence and uncertainty, when experiments are feasible, and how to report applicable research efficiently.

## Boundary Context

- **In scope**: User-observable guidance for deciding whether to research, obtaining and labeling relevant evidence, evaluating experiment feasibility, and communicating findings.
- **Out of scope**: Changes to other skills or standing project guidance; mandatory browsing, experiments, or decision memos for routine work; invented or synthetic data presented as real evidence.
- **Adjacent expectations**: Relevant project guidance may inform applicable research. The skill does not require reading unrelated guidance or changing adjacent documents.

## Requirements

### Requirement 1: Research Applicability
**Objective:** As an agent using the skill, I want clear triggers and skip criteria, so that I can spend research effort where it can affect a decision.

#### Acceptance Criteria
1. When current external facts or materially uncertain tradeoffs could change a decision, the `empirical-research` skill shall identify the decision and the uncertainty or external fact that warrants research.
2. When a routine task does not depend on current external facts or materially uncertain tradeoffs, the `empirical-research` skill shall allow the task to proceed without browsing, experimentation, or a research memo.
3. If the available information does not support a useful research question, the `empirical-research` skill shall state that research is not warranted or identify the missing decision context instead of requiring an experiment.

### Requirement 2: Evidence and Uncertainty
**Objective:** As a reader of research-backed recommendations, I want evidence, inference, and unsupported claims distinguished, so that I can judge the basis and limits of a recommendation.

#### Acceptance Criteria
1. When the skill makes a claim from inspected sources or observed results, the `empirical-research` skill shall identify it as evidence and provide enough source or observation context to locate or understand its basis.
2. When a conclusion extends beyond directly observed evidence, the `empirical-research` skill shall label it as inference and state the relevant uncertainty or limitation.
3. If a material claim cannot be supported by available evidence, the `empirical-research` skill shall identify it as unsupported or omit it, and shall not present invented data as observed evidence.
4. When a claim depends on time-sensitive or externally grounded facts, the `empirical-research` skill shall direct the user to current primary sources and identify when those sources were checked.

### Requirement 3: Experiment Feasibility
**Objective:** As an agent evaluating a hypothesis, I want experiments tied to a measurable decision and feasible data, so that experimentation informs a real choice.

#### Acceptance Criteria
1. When an experiment could help resolve a decision, the `empirical-research` skill shall require a measurable hypothesis or outcome, suitable available real data, and a feasible check before recommending the experiment.
2. If any experiment prerequisite is absent, the `empirical-research` skill shall not require or imply that an experiment was run, and shall state the limitation when it matters to the decision.
3. When an experiment is performed, the `empirical-research` skill shall distinguish its observed result from the interpretation and shall not generalize beyond the data and check performed.

### Requirement 4: Decision Summary
**Objective:** As a decision maker, I want an efficient summary of applicable research, so that I can act while retaining relevant evidence and limitations.

#### Acceptance Criteria
1. When applicable research supports a decision, the `empirical-research` skill shall provide a concise default summary that states the recommendation, decision-relevant evidence, uncertainty, and material limitations.
2. If additional evidence or limitations are necessary to understand the recommendation, the `empirical-research` skill shall allow the summary to exceed a fixed line count.
3. When research is skipped under Requirement 1, the `empirical-research` skill shall not require a decision memo.
