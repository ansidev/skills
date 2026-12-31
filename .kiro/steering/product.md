# Product Overview

This repository curates agent skills and provides a consistent way to install or remove them across supported agent environments. It serves maintainers who author local skills and users who want a reproducible, centrally configured skill setup.

## Core Capabilities

- Maintain self-contained local skills with clear invocation and workflow guidance.
- Declare external and local skill sources and desired installation states in one configuration.
- Apply or preview that desired state across agent-specific and universal skill directories.
- Provide shared runtime helpers, documentation, hooks, and tests for maintained skills.

## Target Use Cases

- Add or update a skill maintained by this repository.
- Select skills from external repositories without vendoring their contents into source control.
- Synchronize configured skill installations, or preview changes before applying them.

## Value Proposition

A single declarative configuration coordinates skills from multiple sources and keeps installation behavior reproducible, while local skill content remains organized and independently maintainable.

---
_Updated: 2026-12-31. Focus on patterns and purpose, not exhaustive features._
