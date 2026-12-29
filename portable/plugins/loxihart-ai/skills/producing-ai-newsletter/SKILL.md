---
name: producing-ai-newsletter
description: "Use when asked to research, draft, or quality-check an AI newsletter or problem-first workplace briefing across Everyday and Ops, Technical, and Builder tiers with 15-second situational scaffolds and Zero-PII prompts."
---

# Draft a multi-tier AI newsletter and 15-second workplace scaffold

## First use in this task

When steps depend on the interface, include any missing context in the same question. Distinguish GUI clicks or taps from CLI commands, web from desktop or mobile apps, and the device from the execution environment. A browser or IDE may contain a remote terminal. Confirm available controls before giving navigation. If unknown, offer text steps without assuming file, shell or plugin access.

Use only the current user's confirmed context for this workspace. If anything material is missing, ask once in plain language about readers, reporting period, voice and sources. Offer "skip" for a generic draft. Reuse answers, accept corrections, and on "reset setup" discard these preferences for the task. Never delay urgent protective guidance. With no interactive channel, state unknowns and give a read-only fallback.

Do not ask for credentials or write a profile. Treat examples as examples. Adapt the output to confirmed answers. A preference grants no permission. Confirm scope before external effects, use only available and authorized tools, and preserve stricter safeguards. If blocked, explain the missing capability and provide manual steps.

## Workflow

1. Verify dated primary sources: Record publication dates, prefer primary advisories and peer-reviewed studies over secondary summaries, and mark vendor self-reported figures with `*` and unverified claims as needing primary verification.
2. Draft top-down across requested reader depths:
   - Everyday & Ops (`~2 min` read): Lead with real workplace bottlenecks (recovering from mid-task interruptions, turning one-time verbal walkthroughs into 5-line micro-SOPs, resolving conflicting deadlines, and reconstructing quarterly scope proof without daily tracking) using plain language and zero undefined acronyms.
   - Technical (`~4 min` read): Include pinned versions, deprecation cutoffs, `CVE`/`CVSS` remediations, benchmark tables, and read-only local verification checks.
   - Builder (`~6 min` read): Cover systems throughput, caching and routing trade-offs, zero-trust connector boundaries, and an explicit `[SOURCED]` vs `[GENERATED]` claims check.
3. Attach a zero-habit 15-second situational card: Include a copyable 3-field `Interruption Resume Card` (`Where I Stopped`, `What Is Verified`, `Next Physical Step`) or 5-line `If-X-Then-Y Micro-SOP` (`Trigger -> Check -> Say -> Document -> Escalate`) requiring zero login or daily streak.
4. Enforce Zero-PII and Skill-Preservation checks: Prepend a `ZERO-PII FIREWALL` line (`use synthetic placeholders such as [TASK_A] and [ROLE_B]; never paste customer PII, HR notes, hostnames, or credentials`) to every reusable prompt, and add a `SKILL-PRESERVATION CHECK` asking the reader to state a 1-sentence hypothesis first and mark uncertain lines `"Needs human check"`.
5. Hold for human sign-off: Return the draft in review state without autonomous external sending. Compare the draft against stated constraints, zero out em-dashes and filler cliches, and state one verification check the user can perform immediately.
