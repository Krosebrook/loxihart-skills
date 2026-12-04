# Content Categories: In the Abstrekkt Newsletter

Six content categories define the newsletter's coverage. Every story must map to at least
one category. Stories that span several categories are stronger lead candidates.

## Category 1: AI Tools & Product Releases

**What this covers:**
- New model releases (Claude, GPT, Gemini, open-weight models)
- Model updates, version bumps, deprecations
- New product features (Claude Code, Cowork, plugins, connectors)
- Platform changes (pricing, API updates, console migrations)
- Developer tooling (Claude Code, Cursor, Antigravity, MCP servers)
- Automation platforms (n8n, Make, Zapier)

**Primary sources:**
- Vendor blogs and changelogs: `anthropic.com/news`, `openai.com/blog`, `blog.google/technology/ai/`
- Model and API docs for each vendor
- GitHub release pages; Hacker News for signal

**Tier routing:**
- Executive: only if it changes what a small business can do or pay. Translate to outcome.
- Technical: all releases with version numbers, benchmarks, migration paths.
- Builder: releases plus strategic analysis (why the vendor made this move).

**Search queries (rotate weekly):**
- `anthropic claude release [month] [year]`
- `openai gpt release [month] [year]`
- `google gemini update [month] [year]`
- `AI model benchmark [month] [year]`
- `claude code update`, `mcp new server release`, `n8n release`

---

## Category 2: AI Strategy & Business Impact

**What this covers:**
- Small and mid-size business AI adoption data
- Market sizing and analyst reports
- AI ROI and productivity studies
- Business model shifts (seat-based to usage-based, outcome pricing)
- Workforce impact studies

**Primary sources:**
- Bloomberg, Reuters, WSJ, FT
- Analyst firms and consulting practice reports
- Earnings calls and investor presentations

**Tier routing:**
- Executive: "Is AI delivering results for businesses like mine?" Plain-English data.
- Technical: usually skip unless it affects tool selection or budgets.
- Builder: full market analysis: funding signals, M&A, competitive positioning.

**Search queries:**
- `small business AI adoption [month] [year]`
- `AI market data funding [quarter] [year]`
- `AI productivity ROI study`

---

## Category 3: Security & AI Risk

**What this covers:**
- Model vulnerabilities (jailbreaks, prompt injection, data extraction)
- AI-powered attacks (deepfakes, phishing, social engineering)
- AI supply chain security (poisoned models, malicious MCP servers, leaked keys)
- Safety research and red-teaming results
- Security features in AI tools

**Primary sources:**
- CISA advisories
- Vendor security and safety blogs
- Academic papers (arXiv, conference proceedings)
- Security research firms and bug bounty disclosures

**Tier routing:**
- Executive: "Are we affected?" framing only.
- Technical: advisories with severity, impact, and action items.
- Builder: vendor response quality, safety positioning, secure agent patterns.

**Search queries:**
- `AI security vulnerability [month] [year]`
- `prompt injection attack [month] [year]`
- `MCP server security`

---

## Category 4: Policy & Regulation

**What this covers:**
- AI legislation and regulation (EU AI Act, US state laws, executive orders)
- Government and vendor relationships
- International competition and export controls
- Legal challenges (copyright, liability, employment)

**Primary sources:**
- Lawfare, Brookings, RAND
- Government publications
- Reuters, AP, Politico
- EU Commission, OECD

**Tier routing:**
- Executive: "Should we be worried?" framing with talking points.
- Technical: only if it affects tool availability or compliance requirements.
- Builder: full analysis with vendor risk implications and the Loxihart Angle.

**Search queries:**
- `AI regulation policy [month] [year]`
- `EU AI Act enforcement`
- `state AI law [year]`

---

## Category 5: Loxihart Build Log

**What this covers:**
- What Kyle shipped this week: agents, skills, workflows, automations
- Experiments and their results, including failures
- Lessons from running AI operations for small businesses
- New Loxihart offers or tools ready for readers

**Primary source:**
- Kyle (verbal or written input). Never invent build results.

**Tier routing:**
- Executive: "What we are building" section. Concrete, outcome-first.
- Technical: tool and integration details, configs, gotchas.
- Builder: architecture decisions, evaluation results, the Loxihart Angle.

**This category requires Kyle's input. It cannot be researched via web search.** At the
start of every draft cycle, ask: "Anything from the Loxihart build log to include this week?"

---

## Category 6: Future Watch (90-180 Day Signals)

**What this covers:**
- Model pre-announcements and roadmap signals
- Beta program openings
- Conference schedules and expected announcements
- Regulatory timelines (comment periods, enforcement dates)
- Funding rounds that signal future product direction

**Primary sources:**
- Vendor beta announcements and model logs
- Conference agendas
- Job postings and filings

**Tier routing:**
- Executive: "Coming Up" section. One sentence per item.
- Technical: "Watch Next Week" section. Upcoming deprecations and maintenance windows.
- Builder: "Radar" section with "watch for" triggers.

---

## Cross-Category Stories

The highest-impact stories span several categories, for example a new agent framework that
is both a tool release (1) and a security concern (3), or a funding round (2) that signals
a roadmap (6). When a story spans 3+ categories, it is almost always the Builder lead and
likely appears in all three tiers.

---

## Weekly Coverage Targets

If any category has zero coverage for 3+ consecutive weeks, flag it to Kyle.

| Category | Min per week | Typical |
|----------|-------------|---------|
| AI Tools & Product Releases | 2 | 3-4 |
| AI Strategy & Business Impact | 1 | 2-3 |
| Security & AI Risk | 1 | 1-2 |
| Policy & Regulation | 0-1 | 1-2 |
| Loxihart Build Log | 1 | 1 |
| Future Watch | 1 | 2-3 |
