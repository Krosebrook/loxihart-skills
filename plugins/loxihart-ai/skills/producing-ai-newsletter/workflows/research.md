# Research Workflow

Triggered by: `research week [N]` or `research [topic]`

## Purpose

Produce one primary-sourced research brief that feeds all three In the Abstrekkt tier drafts (`Everyday & Ops`, `Technical`, `Builder`) plus the week's 15-second situational Field Scaffold. One verified research pass yields three role-calibrated outputs.

## Select scope before collecting inputs

- Weekly roundup: cover the past 7 days (`effective_date >= TODAY - 14 days` for breaking news; keep non-superseded empirical VOC studies with dated attribution). Start with the weekly intake below.
- Monthly roundup: cover the past 30 days. Go directly to the category sweep.
- Named topic or special edition: skip intake and the category sweep. Research only the requested subject and its relevant primary sources, then proceed to Step 4. A date window limits that research. Use as many verified stories as the topic warrants.

## Step 1: In the Abstrekkt Week [N] Intake

Before running web searches on a weekly roundup, collect first-party studio and workplace signals. Present this block and wait for answers (skip items already supplied):

```text
In the Abstrekkt: Week [N] Intake (answer what applies, skip what does not; 2 minutes)
1. Workplace bottleneck: What tripped up real people this week (23-minute interruptions, one-time verbal handoffs, conflicting priorities, or review blanking)?
2. Shipped builds: Any route, MCP server, agent skill, or printable scaffold shipped on abstrekkt.com?
3. Bench friction and metrics: What failed outside happy-path demos, and what test counts, latency deltas, or slopcheck.py scores are verified?
4. Security and governance watch: Any CVE/CVSS advisory, SSRF vector, package backdoor, or model sunset window?
5. Continuity callbacks: Did any forecast from last week's issue resolve, stall, or reverse?
```

## Step 2: Five-Check Lineage Gate and Category Sweep

Run 8 to 12 targeted searches across the six categories in `references/content-categories.md`:

1. Compute `effective_date = min(createdTime, modifiedTime, filename_YYYYMMDD, primary_publication_date)`.
2. Enforce `effective_date >= TODAY - 14 days` on breaking weekly news without blindly dropping non-superseded empirical studies at 60 days.
3. Walk `parentId` 3 levels up on Drive sources and reject `02_Archive`, `11_Archive`, `legacy_setups`, `80_Inbox_Imports`, `Split-Work`, and `flat-corpus`.
4. Block retired prompting acronyms (`COSTAR`, `CRISPE`, `RACE`) and deprecated pre-Gemini-4 SDK flags.
5. Prefer primary vendor blogs, MSRC/NVD records, court filings, and peer-reviewed papers. Mark vendor self-reported figures with `*` and unconfirmed scanner items `[UNVERIFIED: needs primary check]`.

## Step 4: Produce Research Brief

```markdown
# Research Brief: [Week, month, topic or event] ([Date Range])
Compiled: [YYYY-MM-DD]
Sources consulted: [count]

## 15-Second Field Scaffold Candidate
- Card Type: [Interruption Resume Card / 4-Color Index Card Triage / If-X-Then-Y Micro-SOP]
- Trigger Situation: [1-line workplace friction]

## Stories

### [Story ID]: [Claim-Driven Headline]
- Summary: 1-2 plain sentences
- Primary Source: [Clickable URL] ([Publication], `effective_date: YYYY-MM-DD`)
- Category: [Category 1-6]
- Tier Relevance:
  - Everyday & Ops (`tier1_everyday` / `tier1_exec`): [1-3] : [Problem-first workplace angle or "Skip"]
  - Technical (`tier2_tech`): [1-3] : [Version/CVE/CLI angle or "Skip"]
  - Builder (`tier3_builder`): [1-3] : [Architecture/eval/unit-economics angle or "Skip"]
- Studio & Builder Angle: [1 concrete operational lesson]
- Continuity: [Prior week callback or "New thread"]
```

The n8n research brief generator (`tier1_everyday` or legacy `tier1_exec`, `tier2_tech`, `tier3_builder`) produces a compatible brief; reuse it when available.

## Step 5: Present for Sign-Off

Summarize story counts per tier, note any `*` vendor-reported or `[UNVERIFIED]` items, confirm the 15-second Field Scaffold choice, and wait for human sign-off before Stage 2 drafting.
