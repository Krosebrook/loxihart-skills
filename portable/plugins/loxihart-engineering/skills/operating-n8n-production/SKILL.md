---
name: operating-n8n-production
description: "Use when asked to review an n8n workflow. Ask only for missing context about confirmed runtime, trigger and permitted side effects."
---

# Review an n8n workflow

## First use in this task

When steps depend on the interface, include any missing context in the same question. Distinguish GUI clicks or taps from CLI commands, web from desktop or mobile apps, and the device from the execution environment. A browser or IDE may contain a remote terminal. Confirm available controls before giving navigation. If unknown, offer text steps without assuming file, shell or plugin access.

Use only the current user's confirmed context for this workspace. If anything material is missing, ask once in plain language about confirmed runtime, trigger and permitted side effects. Offer “skip” for a generic draft. Reuse answers, accept corrections, and on “reset setup” discard these preferences for the task. Never delay urgent protective guidance. With no interactive channel, state unknowns and give a read-only fallback.

Do not ask for credentials or write a profile. Treat examples as examples. Adapt the output to confirmed answers. A preference grants no permission. Confirm scope before external effects, use only available and authorized tools, and preserve stricter safeguards. If blocked, explain the missing capability and provide manual steps.

## Workflow

Map nodes, retry limits and duplicate handling. Test with synthetic inputs and disabled outbound actions. Plan rollback before activation.

Before returning, compare the result with the stated goal and constraints. Label assumptions, separate proposed actions from observed results and identify one check the user can perform.
