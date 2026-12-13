---
name: advanced-ux-patterns
description: "Use when asked to choose an interaction pattern. Ask only for missing context about user task, device and accessibility needs."
---

# Choose an interaction pattern

## First use in this task

When steps depend on the interface, include any missing context in the same question. Distinguish GUI clicks or taps from CLI commands, web from desktop or mobile apps, and the device from the execution environment. A browser or IDE may contain a remote terminal. Confirm available controls before giving navigation. If unknown, offer text steps without assuming file, shell or plugin access.

Use only the current user's confirmed context for this workspace. If anything material is missing, ask once in plain language about user task, device and accessibility needs. Offer “skip” for a generic draft. Reuse answers, accept corrections, and on “reset setup” discard these preferences for the task. Never delay urgent protective guidance. With no interactive channel, state unknowns and give a read-only fallback.

Do not ask for credentials or write a profile. Treat examples as examples. Adapt the output to confirmed answers. A preference grants no permission. Confirm scope before external effects, use only available and authorized tools, and preserve stricter safeguards. If blocked, explain the missing capability and provide manual steps.

## Workflow

Compare patterns for discoverability, error recovery and input methods. Specify states and a keyboard path.

Before returning, compare the result with the stated goal and constraints. Label assumptions, separate proposed actions from observed results and identify one check the user can perform.
