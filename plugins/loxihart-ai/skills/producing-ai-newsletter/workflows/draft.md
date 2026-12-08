# Draft Workflow

Triggered by: `draft week [N]`, `draft [tier]`, `special edition [topic]`

## Prerequisites

1. **A research brief** from the research workflow (or pasted by Kyle)
2. **Continuity context** from the continuity log
3. **Edition type:** weekly, monthly, or special

If any prerequisite is missing, ask for it first.

## Step 1: Confirm Parameters

```
Drafting: Week [N] [Weekly/Monthly/Special]
Date: [publication date]
Tiers requested: [All 3 / Executive / Technical / Builder]
Research brief: [Available / Need to research first]
Continuity log: [Available / Need from Kyle]
Output formats: [HTML email / Blog markdown / DOCX / Social drafts / All]
```

## Select the draft structure

For a Loxihart creator issue, use the single-tier structure and formats in
`references/loxihart-config.md`. For In the Abstrekkt, route each requested tier:

- Weekly: follow steps 2–4 and the corresponding weekly template.
- Monthly: use Monthly Editions below for sections and lengths. Apply tier writing
  rules and brand styling, then continue at step 5.
- Special: use Special Editions below for the event lead, length, and header.
  Apply tier writing rules, then continue at step 5.

## Step 2: Weekly Content Selection Per Tier

Using the research brief and the Content Routing Matrix in SKILL.md, select stories for
each tier independently. Each tier is a separate editorial decision. For each tier pick:
- **Lead story** (highest relevance for that tier)
- **Supporting stories** (2-4)
- **Stat of the Week** (same stat, framed per tier)
- **Shareable one-liner** (may differ per tier)
- **"Last Week We Said..." callback** (from the continuity log)
- **"Did You Know?" fact**
- **"I Wish a Veteran Told Me" tip** (Executive only)

## Step 3: Draft Each Tier

For weekly editions, read the corresponding template:
- `templates/executive-issue.md` for Tier 1
- `templates/technical-issue.md` for Tier 2
- `templates/builder-issue.md` for Tier 3

Follow the section structure exactly. If content is thin, note it rather than skip it.

### Tier-Specific Writing Rules

**Executive (Tier 1):**
- Define every acronym at first use.
- Every statistic in plain English with a comparison.
- No benchmark names; translate to outcomes.
- Talking points as Q&A: `"If your team asks X..." / "Here's what to say..."`
- Sign-off: "Questions? Reply to this email. If something was unclear, that is on me;
  tell me and I will fix it next week. Kyle Rosebrook, Loxihart"

**Technical (Tier 2):**
- Benchmark table for any model comparison:
  `Model | Benchmark | Context | Input $/1M | Status`
- Version numbers, deprecation dates, and migration paths expected.
- Numbered, specific action items: "1. Migrate off X before [date]. Switch to Y."
- Deprecation warnings in **bold**.
- Sign-off: "Kyle Rosebrook, Loxihart" with a reply link.

**Builder (Tier 3):**
- A **Loxihart Angle** on every major story: "The Loxihart Angle: ..."
- Vendor strategy reads, not feature lists.
- Hard numbers with sources; strategic implications made explicit.
- Architecture pattern observations and per-token cost comparisons.
- Sign-off: "Kyle Rosebrook, Loxihart | In the Abstrekkt"

## Step 4: Apply Hidden Gem Features

Verify all hidden gems from `references/brand-guide.md`:
- [ ] Reading time estimate
- [ ] Stat of the Week
- [ ] "Last Week We Said..." callback
- [ ] Shareable one-liner
- [ ] Source citations with clickable URLs
- [ ] Header / banner
- [ ] "Did You Know?" fact
- [ ] "I Wish a Veteran Told Me" tip (Executive only)
- [ ] "Free This Week" deliverable (all tiers)

## Step 5: Format Output

For monthly and special outputs, replace the weekly title and Wk[N] filename token
with the publication month or dated event name in every format.

Default to HTML email and blog markdown if Kyle does not specify.

### HTML Email
- Inline CSS only; table-based layout; MSO conditional comments
- Loxihart v3 tokens from the brand guide; max width 600px
- Web-safe font fallbacks; `target="_blank"` on links; alt text on images; preheader text

Save as: `InTheAbstrekkt_Wk[N]_[Tier].html`

### Blog Markdown (blog.abstrekkt.com)
- Title: `> In the Abstrekkt: Week [N] ([Tier])`
- Standard markdown, callouts as blockquotes, code in fenced blocks

Save as: `InTheAbstrekkt_Wk[N]_[Tier].md`

### Word .docx
Use the docx skill. Header "IN THE ABSTREKKT", subheader "Week [N] | [Date] | [Tier]",
brand tokens for headings, tables for comparisons, callouts as bordered cells.

Save as: `InTheAbstrekkt_Wk[N]_[Tier].docx`

### Social Cross-Post Drafts
One LinkedIn draft and one X draft built from the one-liner and lead story. Drafts only;
never post.

Save as: `InTheAbstrekkt_Wk[N]_Social_Drafts.md`

## Step 6: Generate Continuity Update

After all drafts, generate the continuity block (see `workflows/continuity.md`) and tell
Kyle: "Copy this into project knowledge to replace the previous log."

## Step 7: Present to Kyle

1. Summary of what was drafted
2. Flags (unverified claims, thin sections, judgment calls)
3. The continuity update block
4. Ask: "Anything to adjust before I produce the final files?"

## Special Editions

- Same 3-tier structure, lead with the event in all tiers
- Executive 300-400 words; Technical 500-600; Builder 800-1000
- Label "SPECIAL EDITION" in the header and note when the regular edition returns

## Monthly Editions

- Executive Monthly (~1200 words): Executive Summary, Month in Review, Competitive
  Landscape (plain English), Talking Points, What's Coming, Decisions for the Month
- Technical Monthly (~2000 words): TL;DR, Model Landscape table, Platform & Tool Changes,
  Security Digest, MCP & Integrations, Action Items, Watch Next Month
- Builder Monthly (~3000 words): TL;DR, Model Landscape + analysis, Vendor Deep-Dive,
  Competitor Intelligence, Agentic Architecture, The Loxihart Angle, Radar

Confirm edition type before drafting.
