# Research Workflow

Triggered by: `research week [N]` or `research [topic]`

## Purpose

Produce one structured research brief that feeds all three tier drafts (Executive,
Technical, Builder). One research pass, three outputs.

## Select scope before collecting inputs

- Weekly roundup: cover the past 7 days. Start with the weekly intake below.
- Monthly roundup: cover the past 30 days. Go directly to the category sweep.
- Named topic or special edition: skip intake and the category sweep. Research only
  the requested subject and its relevant primary sources, then proceed to step 4.
  A date window limits that research. Use as many verified stories as the topic
  warrants. Weekly story counts, category coverage and build-log confirmation apply
  only to roundups with those inputs.

## Step 1: Weekly Loxihart Build Log Intake

Before running web searches, collect Category 5 content from Kyle. Present this block and
wait for answers:

---

**In the Abstrekkt: Week [N] Intake**
*Answer what applies, skip what doesn't. 2 minutes.*

1. **Shipped:** Did you ship an agent, skill, workflow, or automation this week?
2. **Experiments:** Any test results worth sharing, including what failed?
3. **Field notes:** Anything you saw small businesses struggle with or get right with AI?
4. **Offers:** Any new Loxihart offer, tool, or template ready for readers?
5. **Tools:** Any tool you adopted, dropped, or changed your mind about?
6. **Corrections:** Anything from last week's issue that turned out wrong?

---

After Kyle responds:
- Log answers as Category 5 content in the brief
- Route any correction (#6) to the continuity update and "Last Week We Said..." callback
- If everything is skipped, note `[No build log updates this week]` and continue

## Category sweep for weekly and monthly roundups

Run 8-12 targeted searches across the six categories in `references/content-categories.md`.
Fetch vendor blogs directly when possible.

### Source Quality Hierarchy

1. **Vendor primary sources:** official blogs, changelogs, documentation
2. **Established tech press:** The Verge, Ars Technica, TechCrunch, Wired, MIT Tech Review
3. **Financial and business press:** Bloomberg, Reuters, WSJ, FT
4. **Research and policy outlets:** Lawfare, RAND, NIST, academic papers
5. **Developer community:** GitHub, Hacker News (signal, not sourcing)
6. **Social media:** verified vendor accounts only (leads; verify elsewhere)

**Never source from:** AI-generated content farms, SEO aggregators, unattributed posts.

## Step 4: Produce Research Brief

```
# Research Brief: [Week, month, topic or event] ([Date Range])
Compiled: [timestamp]
Sources consulted: [count]

## Breaking / Time-Sensitive
[Anything that needs immediate attention or a special edition]

## Stories

### [Story ID]: [Headline]
- **Summary:** 1-2 sentences
- **Source:** [URL] ([Publication], [Date])
- **Category:** [one of the 6]
- **Tier Relevance:**
  - Executive: [1-3] : [1-line angle or "Skip"]
  - Technical: [1-3] : [1-line angle or "Skip"]
  - Builder: [1-3] : [1-line angle or "Skip"]
- **Loxihart Angle:** [1 sentence on what this means for small-business AI operations]
- **Continuity:** [link to previous coverage, or "New thread"]

[Repeat for 8-15 stories, ordered by total relevance]

## Stat Candidates
[3-5 statistics for Stat of the Week]

## Quote Candidates
[2-3 lines that could become the Shareable One-Liner]

## Gaps & Flags
- [Thin categories this week]
- [Weak sourcing that needs Kyle's verification]
```

The n8n research brief generator (`tier1_exec`, `tier2_tech`, `tier3_builder`) produces a
compatible brief; reuse it when available.

### Relevance Scoring

- **3:** lead candidate for this tier
- **2:** include
- **1:** brief mention or skip
- **Skip:** not relevant for this tier

## Step 5: Present to Kyle

1. Summarize: "Found [N] stories across [N] categories. Top 3 per tier: [list]."
2. Confirm build log items when collected.
3. Ask for the latest continuity log.
4. Wait for sign-off before drafting.

## Edge Cases

- **Slow week:** under 6 qualifying stories, suggest a deep-dive format on 2-3 stories.
  Never pad.
- **Breaking news mid-week:** flag it and ask whether to re-research or fold it in.
- **Conflicting sources:** list each version with its source and let Kyle decide.
