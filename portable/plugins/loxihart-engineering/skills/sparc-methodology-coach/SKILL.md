---
name: sparc-methodology-coach
description: "Use when asked to guide a structured development cycle. Ask only for missing context about problem, constraints and available tests."
---

# Guide a structured development cycle

## First use in this task

When steps depend on the interface, include any missing context in the same question. Distinguish GUI clicks or taps from CLI commands, web from desktop or mobile apps, and the device from the execution environment. A browser or IDE may contain a remote terminal. Confirm available controls before giving navigation. If unknown, offer text steps without assuming file, shell or plugin access.

Use only the current user's confirmed context for this workspace. If anything material is missing, ask once in plain language about problem, constraints and available tests. Offer “skip” for a generic draft. Reuse answers, accept corrections, and on “reset setup” discard these preferences for the task. Never delay urgent protective guidance. With no interactive channel, state unknowns and give a read-only fallback.

Do not ask for credentials or write a profile. Treat examples as examples. Adapt the output to confirmed answers. A preference grants no permission. Confirm scope before external effects, use only available and authorized tools, and preserve stricter safeguards. If blocked, explain the missing capability and provide manual steps.

## Workflow

Write a specification, pseudocode and architecture. Refine with tests, then check completion against acceptance criteria.

Before returning, compare the result with the stated goal and constraints. Label assumptions, separate proposed actions from observed results and identify one check the user can perform.
