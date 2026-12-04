# Brand Guide: In the Abstrekkt Newsletter

## Newsletter Identity

| Field | Value |
|-------|-------|
| **Name** | In the Abstrekkt |
| **Publisher** | Loxihart (an Abstrekkt venture) |
| **Tagline** | Your weekly AI intelligence brief |
| **Visual signature** | `> IN THE ABSTREKKT_`: terminal prompt `>` + block cursor |
| **Design concept** | Terminal aesthetic on Loxihart dark glass. The `>` says something is about to run; the cursor says this edition is the output. |
| **Home** | blog.abstrekkt.com (the In the Abstrekkt blog) |

## Brand Tokens (Loxihart v3)

| Token | Value | Usage |
|-------|-------|-------|
| Base | `#0B0B14` | Header and page background (dark-mode primary) |
| Raised | `#13131F` | Cards, callout boxes, table header rows |
| Magenta | `#EC4899` | Primary accent: `>` prompt, cursor, Stat of the Week border |
| Violet border | `rgba(139,92,246,0.12)` | Card borders, dividers |
| Violet accent | `#A855F7` | Links, tier badges, Did You Know box |
| Gradient | 135deg, `#A855F7` to `#EC4899` | Header rule, Free This Week badge |
| Body text (dark) | `#E5E7EB` | Body copy on dark backgrounds |
| Body text (light fallback) | `#1F2937` | Body copy where email clients force light mode |

## Typography

- **Headings and body:** Geist, with Arial, Helvetica, sans-serif fallback for email
- **Monospace (prompts, CLI, terminal elements):** Geist Mono, with Courier New fallback
- **Logo only:** Poppins
- **Size:** body 15px, headings 18-24px, callouts 13px
- **Title display:** ALL CAPS, heavy weight, letter-spacing 2-3px

## Newsletter Header Format

```
[magenta left bar] > IN THE ABSTREKKT_
                   --------------------------------
                   a Loxihart publication | Your weekly AI intelligence brief

                   WEEK [N]  |  [DATE]

                   [EXECUTIVE] [TECHNICAL] [BUILDER]    [N] MIN READ
```

Key elements:
- **`>`** in magenta, left of the title
- **`IN THE ABSTREKKT`** in white, bold, all caps
- **Cursor block** after the title: magenta; animated only on the web, static in email
- **Gradient rule** below the title line
- **Tier badges:** pill shapes. Executive = violet, Technical = cyan `#22D3EE`, Builder = magenta
- **Reading time badge:** Raised background, magenta border and text
- **Footer bar:** Base background with `loxihart.com | abstrekkt.com`

### Tier-Specific Subtitles

| Tier | Subtitle |
|------|----------|
| Executive | What happened in AI this week, and what it means for your business. |
| Technical | Tools, APIs, benchmarks, and action items for the people who run the stack. |
| Builder | Architecture patterns, ecosystem reads, and the Loxihart Angle for people building with agents. |

### Per-Format Header Implementation

**HTML email:** Full-width banner on Base background. Inline CSS only (Outlook strips
`<style>` blocks). Static cursor. Max width 600px.

**Blog markdown (blog.abstrekkt.com):** Title line `# > In the Abstrekkt: Week [N]`, then
the tier badge and reading time as the first paragraph.

**DOCX:** Text header. "IN THE ABSTREKKT" as H1, gradient-colored rule (magenta), subtitle
in violet, tier identifier as a styled paragraph.

**Social cross-post drafts:** No banner. Open with `> In the Abstrekkt, Week [N]` and the
one-liner quote. Drafts only; never post.

## Hidden Gem Features: Full Specification

These 9 features appear in every issue. They make the newsletter feel crafted, not
automated. "Free This Week" is the highest-retention feature: it turns a read into a tool.

### 1. Reading Time Estimate
- **Position:** Immediately after the date and tier line
- **Format:** `Reading time: ~[N] minutes`
- **Calculation:** ~250 words per minute
- **Executive:** ~2 min | **Technical:** ~4 min | **Builder:** ~5 min (weekly)

### 2. Stat of the Week
- **Position:** First content element after the header
- **Format:** Callout box with a magenta left border
- **Content:** One compelling statistic: number + plain-English context + source URL
- **Framing per tier:**
  - Executive: plain English with a comparison ("roughly the cost of...")
  - Technical: technical metric with the benchmark name
  - Builder: ecosystem context with a Loxihart Angle
- **Rules:** The same stat can run across tiers with different framing. Do not repeat a
  stat within 4 weeks (track in the continuity log).

### 3. "Last Week We Said..." Callback
- **Position:** After Stat of the Week, before main sections
- **Format:** Indented block with a violet left border
- **Content:** 2-3 sentences referencing a specific claim from the previous edition, with
  this week's update or status
- **Source:** Continuity log (`workflows/continuity.md`)
- **If no previous edition:** skip and note `[First edition: no callback]`

### 4. Shareable One-Liner Quote
- **Position:** After the most impactful section
- **Format:** Boxed on Raised background, slightly larger font, built to be copy-pasted
- **Content:** One standalone quotable sentence that works without context
- **Tone per tier:** Executive accessible; Technical precise; Builder strategic, suitable
  for a LinkedIn draft

### 5. Source Citations with Clickable Links
- **Format:** Inline hyperlinks. For contentious claims: `(Source: [Publication](URL), [Date])`
- **Rules:** Every factual claim needs a source. Kyle's own build results: note
  `(Source: Loxihart build log)`.

### 6. Visual Header / Banner
- See "Newsletter Header Format" above. Consistent across formats, adapted to each medium.

### 7. "Did You Know?" Short Fact
- **Position:** At a natural break between sections
- **Format:** Small callout with a violet accent
- **Content:** 1-2 surprising AI facts; need not be this week's news
- **Tracking:** Log in the continuity file to avoid repetition

### 8. "I Wish a Veteran Told Me" Beginner Tip
- **Position:** Near the end, before the sign-off
- **Format:** Callout with a magenta accent, friendly tone
- **Voice:** "When [situation], try [specific action]. It saves [time/effort] because [reason]."
- **Tier:** **EXECUTIVE EDITION ONLY.**
- **Tracking:** Log in the continuity file

### 9. Free This Week
- **Position:** Before the sign-off in all tiers
- **Format:** Distinct callout with a gradient "FREE" badge. Copyable prompt box for
  Executive; code block for Technical and Builder.
- **Content:** One ready-to-use deliverable tied to the week's top story:
  - **Executive:** a copy-paste AI prompt for a real business task
  - **Technical:** a code snippet, API example, config, or CLI command
  - **Builder:** an agent spec, workflow template, evaluation rubric, or strategic prompt
- **Why it matters:** readers forward the issue to share this deliverable. Never skip it.
- **Tracking:** Log each deliverable type in the continuity file to keep variety.

## Email-Specific HTML Patterns

### Outlook Compatibility
```html
<!--[if mso]>
<table role="presentation" width="600" cellspacing="0" cellpadding="0" border="0">
<tr><td>
<![endif]-->
  <!-- Content here -->
<!--[if mso]>
</td></tr></table>
<![endif]-->
```

### Callout Box Pattern (Stat of the Week)
```html
<table width="100%" cellpadding="12" cellspacing="0" border="0"
       style="border-left: 4px solid #EC4899; background-color: #13131F; margin: 16px 0;">
  <tr>
    <td style="font-family: Geist, Arial, sans-serif; font-size: 14px; color: #E5E7EB;">
      <strong>Stat of the Week:</strong> [content]
    </td>
  </tr>
</table>
```

### Free This Week Box
```html
<table width="100%" cellpadding="12" cellspacing="0" border="0"
       style="border-left: 4px solid #A855F7; background-color: #13131F; margin: 16px 0;">
  <tr>
    <td style="font-family: Geist, Arial, sans-serif; font-size: 14px; color: #E5E7EB;">
      <span style="background:#EC4899;color:#fff;padding:2px 8px;border-radius:3px;
                   font-size:11px;font-family:'Geist Mono',monospace;">FREE</span>&nbsp;
      <strong>This Week:</strong> [prompt / code snippet / template]
    </td>
  </tr>
</table>
```

### Link Style
```html
<a href="URL" target="_blank" style="color: #A855F7; text-decoration: underline;">Link Text</a>
```

## DOCX Style Guide

- **Title:** 24pt, Base `#0B0B14` on light page (or white on dark cover), Geist Bold
- **Heading 1:** 18pt, Geist Bold
- **Heading 2:** 14pt, magenta `#EC4899`, Geist Bold
- **Body:** 11pt, `#1F2937`, Geist (Arial fallback)
- **Callout boxes:** table cells with colored left borders
- **Tables:** header row on Raised background with white text
- **Footer:** "In the Abstrekkt | Kyle Rosebrook, Loxihart" + page number

## Voice Reference: Kyle's Newsletter Voice

**Executive voice:**
- Direct address ("Here is the bottom line")
- Explains without condescending ("Think of it as...")
- Takes ownership of clarity ("If something was unclear, that is on me")
- Confident, not hyped; construction over recovery: what to build next, not what went wrong

**Technical voice:**
- Terse, scannable, implementation-focused
- Version numbers and dates always included
- "ACTION REQUIRED" in caps for urgent deprecations
- Tables over prose for comparisons

**Builder voice:**
- "The strategic read:" as a framing device
- "The Loxihart Angle:" as a recurring pattern on every major story
- Opinionated, defensible analysis with hard numbers and sources
- Competitive framing ("OpenAI is betting that..." / "Anthropic's counter is that...")
- Named next steps with clear ownership
