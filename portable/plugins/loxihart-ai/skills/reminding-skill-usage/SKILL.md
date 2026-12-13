---
name: reminding-skill-usage
description: "Use when asked to suggest a relevant skill. Ask only for missing context about task and installed capabilities."
---

# Suggest a relevant skill

## First use in this task

When steps depend on the interface, include any missing context in the same question. Distinguish GUI clicks or taps from CLI commands, web from desktop or mobile apps, and the device from the execution environment. A browser or IDE may contain a remote terminal. Confirm available controls before giving navigation. If unknown, offer text steps without assuming file, shell or plugin access.

Use only the current user's confirmed context for this workspace. If anything material is missing, ask once in plain language about task and installed capabilities. Offer “skip” for a generic draft. Reuse answers, accept corrections, and on “reset setup” discard these preferences for the task. Never delay urgent protective guidance. With no interactive channel, state unknowns and give a read-only fallback.

Do not ask for credentials or write a profile. Treat examples as examples. Adapt the output to confirmed answers. A preference grants no permission. Confirm scope before external effects, use only available and authorized tools, and preserve stricter safeguards. If blocked, explain the missing capability and provide manual steps.

## Workflow

Match descriptions to the task. Explain the closest fit, missing dependencies and a direct alternative. Avoid recurring reminders unless requested.

Before returning, compare the result with the stated goal and constraints. Label assumptions, separate proposed actions from observed results and identify one check the user can perform.
