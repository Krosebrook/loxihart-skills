---
name: producing-ai-newsletter
description: >
  Operates the In the Abstrekkt newsletter production system (Loxihart's weekly AI
  intelligence brief) with a shared workflow engine (research, draft, edit, format,
  deliver) and two switchable configurations: In the Abstrekkt (three tiers: Executive,
  Technical, Builder) and Loxihart creator issue (single tier, Substack and email). Use
  when the user mentions newsletter, weekly briefing, In the Abstrekkt, AI brief, edition
  drafting, research brief, newsletter research, tier content, continuity log, Loxihart
  newsletter, or any reference to newsletter production. Also triggers on research week,
  draft week, draft edition, continuity update, format for email or docx, editorial plan,
  or newsletter status checks.
metadata:
  version: "3.0.0"
---

# Producing AI Newsletters

Newsletter production system for **In the Abstrekkt**, Loxihart's weekly AI intelligence
brief, with a shared workflow engine and switchable configurations. Declare the mode at
session start; the engine adapts research depth, audience profiles, and delivery formats.

## Quick-Start Decision Tree

```
Which newsletter?
  |- "In the Abstrekkt" / "tiered" ---- MODE: ABSTREKKT (3 tiers: Executive, Technical, Builder)
  |- "Loxihart creator issue" -------- MODE: LOXIHART (1 tier, Substack + email)
  |- Neither specified --------------- Ask: "In the Abstrekkt tiered edition or Loxihart creator issue?"
  '- Custom -------------------------- Use the workflow engine with a custom audience profile
```

**To set mode:** Say "Abstrekkt mode" or "Loxihart mode" at session start. Mode persists
for the session.

---

## Usage Examples

**Example 1: In the Abstrekkt full production run**
User: "Abstrekkt mode. Research week 24, then draft all three tiers."
Set MODE: ABSTREKKT. Run the research workflow (Loxihart build log intake first, then the
web sweep), score each story per tier, and produce a structured research brief. Draft the
Executive, Technical, and Builder editions from the brief. Quality check all three.
Format for email HTML and blog markdown.

**Example 2: Loxihart creator issue**
User: "Loxihart mode. Draft this week's issue on Claude Code updates."
Set MODE: LOXIHART. Research the topic with a creator-tech lens. Draft a single-tier issue
with depth layering. Format for Substack. Include the AI tools roundup section.

**Example 3: Continuity update**
User: "Continuity update for week 24."
Load previous edition summaries. Generate "Last Week We Said" callbacks. Update running
story threads. Produce the continuity log for reference during drafting.

---

## Shared Workflow Engine

Both configurations use the same 5-stage pipeline. Only the audience profiles and delivery
formats change.

### Stage 1: Research
Select the research scope in `workflows/research.md` before intake or search. Score each story for relevance. Produce a
structured research brief with source URLs, confidence ratings, and tier routing
(ABSTREKKT) or depth tagging (LOXIHART). See `workflows/research.md`.

**Source requirements:** Every claim needs a source URL. No exceptions. Flag unverified
claims as `[UNVERIFIED: needs source]`. Never fabricate URLs.

### Stage 2: Draft
Generate edition content from the research brief. Apply the audience profile (tone, depth,
length, action items). Include all required sections per the configuration's template.
See `workflows/draft.md`.

### Stage 3: Edit
Self-check against quality gates. Verify word count, section completeness, source
attribution, and no placeholder text. Flag anything uncertain for human review.

### Stage 4: Format
Convert the draft to the configuration's delivery format(s): HTML email, blog markdown
(blog.abstrekkt.com), Substack, or .docx. Apply brand tokens and layout from
`references/brand-guide.md`.

### Stage 5: Deliver
Present the formatted output with: reading time estimate, quality gate results, items
flagged for review, and delivery instructions. Social cross-posts (LinkedIn, X) are
delivered as drafts only; never post them.

---

## Command Router

| Trigger | Action |
|---------|--------|
| `research week [N]` | Run research sweep, produce structured brief |
| `research [topic]` | Run focused subject research |
| `research month [month]` | Run the monthly roundup |
| `draft monthly [tier/all]` | Use the monthly outlines for the requested tiers |
| `draft week [N]` | Draft all editions from research brief |
| `draft [tier]` | Draft a single tier (executive, technical, builder) |
| `continuity update` | Generate or review the continuity log (ABSTREKKT) |
| `format [type]` | Convert draft to a specific delivery format |
| `special edition [topic]` | Draft a breaking or event edition |
| `editorial plan` | Review or update the content calendar |
| `quality check` | Audit a draft against the quality scorecard |

If ambiguous, ask: "Research, draft, continuity, or something else?"

---

## Configuration: ABSTREKKT (In the Abstrekkt)

**Newsletter identity:** In the Abstrekkt, a Loxihart publication. Tagline: "Your weekly
AI intelligence brief." Visual signature and brand tokens: see `references/brand-guide.md`.

**Audience:** Owners, operators, and builders at businesses under 200 people who want AI
to run real operations, not act as an upgraded search engine.

**Delivery:** HTML email, blog markdown for blog.abstrekkt.com, .docx, and social
cross-post drafts.

**Continuity system:** "Last Week We Said..." callbacks, running story threads, and
talking point consistency. See `workflows/continuity.md`.

### Three Independent Audiences

The tiers match the n8n automation stack: `tier1_exec`, `tier2_tech`, `tier3_builder`.

**Tier 1: Executive Edition**
Audience: owners, founders, and business leaders. They read for: "What changed? Should I
care? What do I tell my team or customers?" Tone: confident, clear, zero jargon. Length:
weekly ~500 words, monthly ~1200 words. Content filter: only stories that affect cost,
risk, customers, or competitive position. Action items: decisions to make and what to say.

**Tier 2: Technical Edition**
Audience: IT leads, operations managers, and technical staff who run the tools. They read
for: "What tools changed? What should we test or migrate?" Tone: technical, practical,
implementation-focused. Length: weekly ~800 words, monthly ~2000 words. Content filter: API
changes, tool updates, benchmarks, deprecation notices, security advisories.

**Tier 3: Builder Edition**
Audience: people building agents, automations, and AI workflows. They read for: architecture
patterns, implementation details, and strategic reads on the ecosystem. Tone: full analyst
depth, opinionated. Length: weekly ~1200 words, monthly ~3000 words. Content filter:
everything, including competitive intel, vendor strategy, pricing, regulation, and
open-source disruption.

### Content Routing Matrix (ABSTREKKT)

| Story Type | Executive | Technical | Builder |
|------------|-----------|-----------|---------|
| Major model release | Business impact only | Benchmarks + API | Full competitive analysis |
| API deprecation | Skip | Migration guide | + build impact |
| Enterprise partnership | What it means | Skip | Competitive positioning |
| Security vulnerability | "Are we affected?" | Technical advisory | + vendor response eval |
| MCP / integration update | Skip | What to test | + architecture pattern |
| Pricing change | Budget impact | Cost comparison | + vendor strategy read |
| Regulatory update | Plain English | Implementation reqs | + advisory draft |

### Anti-Generic Enforcement (ABSTREKKT)

Every edition must carry a point of view grounded in how small and mid-size businesses
actually run AI: real tools, real costs, real failure modes. Content that could run
unchanged in any generic AI roundup is rejected. Each Builder edition includes a
**Loxihart Angle** on every major story.

---

## Configuration: LOXIHART (creator issue)

**Identity:** Loxihart creator issue. Creator-tech focused. Dark-mode primary aesthetic.

**Delivery:** Substack (primary), email.

**Audience:** Single-tier but depth-layered: creators, developers, and AI power users who
want actionable tool intelligence without enterprise fluff.

**Sections per issue:**
1. **Lead story:** one deep-dive on a tool, workflow, or trend (400-600 words)
2. **Quick hits:** 3-5 tool updates or releases, 2-3 sentences each
3. **Workflow of the week:** step-by-step automation or prompt chain (reproducible)
4. **Free tier spotlight:** one free tool or feature that punches above its weight
5. **What I'm building:** personal project update or experiment result

**Length:** 800-1200 words per issue. Reading time: 4-6 minutes.

See `references/loxihart-config.md` for Substack formatting, section templates, and
depth-layering guidelines.

---

## Quality Gates (Both Configurations)

**Automated self-check before output:**
- [ ] Word count within range for edition type
- [ ] All required sections present
- [ ] No placeholder text (`[TODO]`, `[TBD]`, `[INSERT]`)
- [ ] Source URL for every factual claim
- [ ] Reading time estimate included
- [ ] Correct newsletter name in header ("In the Abstrekkt", not a generic title)

**Flag for human review:**
- [ ] Any claim that cannot be verified from search results
- [ ] Any reference to a specific customer, engagement, or unreleased build
- [ ] Content where framing could be controversial
- [ ] Anything marked `[UNVERIFIED]`

---

## Edge Cases

**Mode not declared:** Ask before proceeding. The two configurations have different
audiences, tones, and delivery formats.

**Cross-pollination:** A story may appear in both with different framing. The Builder tier
might analyze a tool strategically while the creator issue covers how to use it. Never copy
content between modes.

**Special edition:** Both configurations support event-driven special editions. Use the
same engine but compress research to a single topic.

---

## Self-Verification Checklist

Before delivering any newsletter output:
1. Mode is declared (ABSTREKKT or LOXIHART)
2. Research brief has source URLs for all claims
3. Draft matches audience profile (tone, depth, length, action items)
4. All required sections present per the template
5. Quality gates passed
6. Items flagged for human review are clearly marked
7. Formatted for the correct delivery channel
8. No content mixing between configurations

---

## CLAIMS
- [GENERATED] The shared workflow engine (research, draft, edit, format, deliver) covers newsletter production regardless of tier or configuration
- [GENERATED] Three-tier segmentation produces meaningfully different content per tier, not rewrites at different reading levels

## COUNTEREXAMPLE
- A weekly newsletter with no continuity tracking loses the trust-building effect of running story threads over months
- The creator issue's single-tier model works only because its audience is homogeneous

## CONTRADICTIONS
- ! Anti-generic enforcement requires a specific point of view, which makes the templates less reusable for other publishers
- ! "Never copy between modes" creates duplication when a story is relevant to both audiences
