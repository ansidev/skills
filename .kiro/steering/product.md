# Product Overview

This repository curates and maintains reusable agent skills for software development and knowledge work. It serves developers who want repeatable workflows installed across supported coding agents, with repository-managed desired state and self-contained skill instructions.

## Core Capabilities

- Define installable skills with clear invocation, workflow, and stop conditions.
- Manage skill sources, per-skill desired state, and agent destinations from a single configuration.
- Provide reusable command workflows for issue lifecycle, worktree changes, research, and knowledge-base operations.
- Document prerequisites and shared runtime contracts so skills can be used and maintained reliably.
- Validate behavior with focused Python contract tests for scripts and workflow invariants.

## Target Use Cases

- Install or remove selected skills across coding-agent environments.
- Give an agent a durable, repeatable procedure for a multi-step development task.
- Maintain shared adapters and helper scripts without coupling every skill to one host.
- Check that documented skill contracts match their implementation.
- Select skills from external repositories without vendoring their contents into source control.
- Preview or synchronize configured skill installations.

## Value Proposition

The repository keeps skill content, desired installation state, prerequisites, and contract checks together. A single declarative configuration coordinates skills from multiple sources and keeps installation behavior reproducible, while local skill content remains organized and portable.

---
_Updated 2026-12-31: based on the repository overview and current skill layout._