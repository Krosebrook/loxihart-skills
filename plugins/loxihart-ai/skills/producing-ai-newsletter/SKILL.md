---
name: producing-ai-newsletter
description: 'Operates the In the Abstrekkt weekly AI briefing and 15-second workplace scaffold system (Everyday and Ops, Technical, Builder, plus single-tier dispatches) across abstrekkt.com/newsletter, Substack, HTML email, Markdown, print PDF, and .docx, plus an isolated Loxihart Operator Brief mode. Enforces problem-first Tier 1 workplace bottlenecks, 15-second situational Field Scaffolds, Zero-PII synthetic-data firewalls, Skill-Preservation Checks, 14-day news lineage, and slopcheck 0/0 gates. Triggers on: newsletter, weekly briefing, In the Abstrekkt, Everyday and Ops tier, Loxihart operator brief, research week, draft week, research topic, continuity update, format for email or docx, or newsletter quality check. Do NOT use for multi-post HTML essay series (shipping-branded-essay-series) or single social posts (generating-social-posts).'
metadata:
  version: "3.1.0"
  effective_date: "2026-12-29"
---

# Producing AI newsletters

Brand-isolated AI newsletter and workplace-scaffold engine running one shared 5-stage pipeline (`Research -> Draft -> Edit -> Format -> Human-Approved Deliver`) anchored on In the Abstrekkt (`abstrekkt.com/newsletter`, `abstrekkt.com/blog`, Substack, `.docx`, PDF, and email), with an optional isolated Loxihart Operator Brief mode (`loxihart.com`) for commercial B2B Zero-Prompt workflows. Legacy `THE PROMPT` and former-employer strings stay retired (`"a managed IT firm"` ceiling on historical anecdotes; zero corporate `LLC` suffix on Abstrekkt).

## When to use

- Activate when researching, running weekly intake, drafting, editing, formatting, building mastheads, generating 15-second situational workplace cards, tracking prediction continuity, or auditing weekly or special-edition AI briefings (`In the Abstrekkt`, `Everyday & Ops / Technical / Builder`, `Loxihart operator brief`, `research week [N]`, `research [topic]`, `draft week [N]`, `continuity update`).
- Default to In the Abstrekkt (`MODE: ABSTREKKT-3TIER`) unless the user explicitly requests the commercial Loxihart Operator Brief (`MODE: LOXIHART-B2B`).
- Do NOT use for multi-part standalone HTML essay series (`shipping-branded-essay-series`), single LinkedIn/X social posts (`generating-social-posts`), or quarterly SEO keyword gap analysis (`researching-content-opportunities`).

## Five End-User Demand Pillars (100/100 VOC Contract)

Every In the Abstrekkt issue and `/newsletter` build must satisfy all five Voice-of-Customer pillars:

1. Problem-First Tier 1 (`Everyday & Ops`, `tier1_everyday`; legacy automation alias `tier1_exec`): Lead Tier 1 with atomic situational workplace bottlenecks rather than vendor horse-race recaps. Anchor stories on 23-minute interruption recovery (Gloria Mark, UC Irvine), `"they showed me once"` tribal walkthrough capture, new-supervisor boundary resets (`82%` of new supervisors receive zero formal training and `60%` fail within 24 months, CCL/CMI; managers drive `70%` of engagement variance, Gallup), and quarterly self-evaluation / quiet-scope evidence without daily logging (`95%+` of manual daily trackers fail within 21 days; `68%` lose achievement data; `78%` absorb quiet scope growth while `22%` negotiate, JobSage).
2. Zero-Habit 15-Second Mobile Field Scaffolds (`[15-SECOND FIELD SCAFFOLD]`): Ship an interactive or printable 15-second situational card requiring zero login, zero daily streak, and zero weekly reading habit:
   - `Interruption Resume Card` (3 fields: `Where I Stopped`, `What Is Verified`, `Next Physical Step`)
   - `4-Color Index Card Triage` (`Blue` active pointer max 5 steps, `Yellow` verified record, `White` 10-second interrupt buffer, `Green` human commitments first)
   - `If-X-Then-Y Micro-SOP & Boundary Script` (`Trigger -> Check -> Say -> Document (Zero-PII) -> Escalate`)
3. Strict Brand-Lane Wall (`Abstrekkt` vs. `Loxihart`): Keep In the Abstrekkt 100% free plain-English cognitive scaffolding and open builder AppSec/MCP teardowns (`abstrekkt.com/newsletter`, zero commercial B2B sales CTAs, zero agency pricing tiers, zero `LLC` suffix). Keep commercial B2B Zero-Prompt governance offers strictly inside `MODE: LOXIHART-B2B` (`references/loxihart-config.md`).
4. Zero-PII & Anti-Surveillance Firewall (`[ZERO-PII FIREWALL]`): Because `51%` of U.S. adults skip chatbots (`54%` citing privacy, `45%` distrust, Pew Research Center Oct 9, 2026) and `77%` of SMBs lack an AI data policy (Enova/OnDeck Nov 2026), prepend a 1-line synthetic-placeholder rule (`[TASK_A]`, `[ROLE_B]`; zero customer PII, HR/1:1 notes, credentials, or private employer records) to every `[FREE THIS WEEK]` prompt or CLI check.
5. Junior Skill-Preservation Check (`[SKILL-PRESERVATION CHECK]`): Because passive AI delegation degrades conceptual mastery (`arXiv:2601.20245v3`, Shen & Tamkin Nov 23, 2026; `-0.03 SD` junior vs `+0.45 SD` senior gain, Autor et al. NBER 35720 Oct 2026), require a 1-sentence human hypothesis or expected-output check before running any prompt, and keep explicit permission to flag uncertain items `"Needs human check"`.

## Gemini 4 model and execution routing

Assign each stage of the 5-stage engine to the matching December 2026 Gemini 4 model ([Choosing a Model](https://aistudio.google.com/docs/choosing-a-model)):

1. Stage 1 parallel research and Stage 4 format conversion (`gemini-4-hydrogen`): Use `gemini-4-hydrogen` (`$1.50/$7.50` per 1M tokens, `$0.075` cached, Free tier available; [Gemini 4 Hydrogen Docs](https://aistudio.google.com/docs/whats-new-gemini-4-hydrogen)) at `thinking_level: "high"` for parallel web and Drive search batching, 14-day breaking-news recency checks, and background supersession checks. Drop to `thinking_level: "medium"` in Stage 4 when converting locked prose into Substack Markdown, `.docx`, print PDF HTML, or HTML email.
2. Stage 2 multi-tier drafting (`gemini-4-neon`): Route Stage 2 edition drafting (top-down 3-tier In the Abstrekkt suites or long-form field dispatches) to `gemini-4-neon` (`$3.00/$15.00` per 1M tokens, `$0.15` cached; [Gemini 4 Neon Docs](https://aistudio.google.com/docs/whats-new-gemini-4-neon)) at `thinking_level: "high"` (`automatic_continuation=True` in `google-genai>=2.34.0`; use `background=True` above `65,536` tokens).
3. Stage 3 adversarial and provenance gate (`gemini-4-carbon`): Chain via `previous_interaction_id` to `gemini-4-carbon` (`$4.00/$20.00` Standard, `$2.00/$10.00` Batch/Flex; [Gemini 4 Carbon Docs](https://aistudio.google.com/docs/whats-new-gemini-4-carbon)) at `thinking_level: "medium"` or `"high"` when auditing analyst claims, `CVE`/`CVSS` advisories, vendor self-reported benchmarks (`*`), Zero-PII compliance, or cross-brand isolation.
4. Implicit caching and API hygiene: Never pass `temperature`, `top_p`, `top_k`, `thinking_budget`, or explicit `cached_content`. Place the active brand configuration, continuity ledger, and verified Stage 1 research brief FIRST in `input` (`>= 4,096` tokens activates 95% implicit caching across all three tier drafts) and place the specific tier command LAST.

## Quick-start routing and command router

```text
Which publication mode?
  |-- "In the Abstrekkt" (3-Tier Suite) ---------> MODE: ABSTREKKT-3TIER (Everyday & Ops, Technical, Builder on abstrekkt.com/newsletter)
  |-- "In the Abstrekkt" (Single Dispatch) ------> MODE: ABSTREKKT-DISPATCH (Creator-tech essay + 5-part bench dispatch)
  |-- "Loxihart Operator Brief" -----------------> MODE: LOXIHART-B2B (Governed B2B Zero-Prompt Ambient HITL brief, zero THE PROMPT naming)
  `-- Unspecified -------------------------------> Default to MODE: ABSTREKKT-3TIER (or ask if single-dispatch vs 3-tier is ambiguous)
```

| Command Trigger | Stage & Action |
| :--- | :--- |
| `research week [N]` | Run bench + workplace bottleneck intake, execute Stage 1 sweep (`workflows/research.md`), and output role-routed research brief |
| `research [topic]` | Skip intake and the category sweep; research only the named subject and primary sources (`workflows/research.md`) |
| `draft week [N]` | Run Stage 2 top-down (`Builder -> Technical -> Everyday & Ops`) off the cached Stage 1 brief (`workflows/draft.md`) |
| `draft [tier]` | Draft a single target tier (`everyday` / `tier1_everyday` / legacy `tier1_exec`, `technical` / `tier2_tech`, `builder` / `tier3_builder`, or `dispatch`) |
| `continuity update` | Audit `[CONTINUITY CHECK · LAST WEEK WE SAID]` forecast ledger and 4-week stat deduplication log (`workflows/continuity.md`) |
| `format [type]` | Run Stage 4 conversion (`substack`, `email`, `docx`, `pdf-html`, `markdown`, `masthead-jsx`, `base44-route`) |
| `special edition [topic]` | Produce a breaking-release, `CVSS 8.0+` security-advisory, or policy special issue |
| `editorial plan` | Review or update `In the Abstrekkt | Production Hub` quarterly themes and category rotation (`references/content-categories.md`) |
| `quality check` | Audit a draft against the 5 VOC pillars, 14d news / supersession gate, brand wall, and `slopcheck.py` (`0/0`) |

## Shared 5-stage workflow engine

### Stage 1: Bench intake, workplace bottleneck check, and supersession gate

Follow `workflows/research.md`. Capture active studio builds, production failures, bench metrics, security advisories, continuity callbacks, and the week's sharpest frontline workplace bottleneck. Pass every source through five lineage checks:

1. Compute true `effective_date`: `effective_date = min(createdTime, modifiedTime, filename_YYYYMMDD, primary_publication_date)` so Drive syncs cannot spoof recency.
2. Enforce 14-day breaking-news window without blind 60-day drops: Breaking weekly news requires `effective_date >= TODAY - 14 days` (except date-stamped continuity callbacks). Never auto-drop background specs, empirical VOC studies, or protocols at 60 days; reject them only when explicitly superseded, and use `> 60` days strictly to re-verify mutable figures (pricing, SDK flags).
3. Run 3-level ancestor archive check: Walk `parentId` 3 levels up on Drive files and reject `02_Archive`, `11_Archive`, `legacy_setups`, `80_Inbox_Imports`, `Split-Work`, and `flat-corpus`.
4. Enforce supersession blocklist: Reject retired prompting acronyms (`COSTAR`, `CRISPE`, `RACE`, `CREATE`, `GOLDEN`), blank-box prompt homework for non-technical staff, and deprecated pre-Gemini-4 flags (`temperature` on reasoning models, `thinking_budget`, `cached_content` on Gemini 4, `gemini-2.5-*`).
5. Attach primary citations and role angles: Prefer primary vendor blogs, MSRC/NVD CVE records, court/SEC filings, and peer-reviewed studies over secondary aggregators. Attach a clickable primary URL + `effective_date` to every external claim, mark vendor self-reported benchmarks with `*`, and mark unconfirmed feed summaries `[UNVERIFIED: needs primary check]`.

### Stage 2: Top-down drafting

Follow `workflows/draft.md`. Keep at least 25% first-party studio proof and operational teardowns alongside external signals. Draft top-down (`Tier 3 Builder -> Tier 2 Technical -> Tier 1 Everyday & Ops`) so all three editions compress one verified factual base while translating Tier 1 into zero-jargon workplace relief (`templates/everyday-ops-issue.md`; legacy path `templates/executive-issue.md`).

### Stage 3: Edit, Zero-PII, Skill-Preservation, and anti-slop gate

Verify word counts, section completeness, inline primary URLs, `[15-SECOND FIELD SCAFFOLD]` presence, `[ZERO-PII FIREWALL]` + `[SKILL-PRESERVATION CHECK]` on every tier, zero `[TODO]`/`[TBD]` tokens, zero em-dashes or en-dashes, zero negative parallelisms (`"It's not X, it's Y"`), zero pseudo-telemetry prefixes (`00 ·` / `01 / PRINCIPLE`), zero emoji feature icons, zero retired `THE PROMPT` or corporate `LLC` strings, and `0` errors + `0` warnings on `python3 -B scripts/slopcheck.py --scan`.

### Stage 4 and Stage 5: Format, HITL SHA release gate, and deliver

Render into target formats using locked palettes from `references/brand-guide.md` (or `references/loxihart-config.md` when `MODE: LOXIHART-B2B` is explicitly active). Hold every edition in `PAUSED` (`Status: "Draft"` in Notion `Newsletter Drafts`) alongside a 5-field approval card (`Edition & Tiers`, `Word Count & Read Time`, `Source Validity Summary`, `Epistemic / Risk Flags`, `Target Channels`) until human sign-off (`PAUSED -> SIGNED · sha256:<8-hex>`).

## Brand configurations

### Configuration A: In the Abstrekkt (canonical default · `abstrekkt` lane)

See `references/brand-guide.md`. Ships on `abstrekkt.com/newsletter` and `abstrekkt.com/blog` (`kyle@abstrekkt.com`, zero `LLC` suffix, zero commercial B2B SKUs) across Hobonichi Pop (`#F7F8FA`, `#11161F`, `#1B4DFF`, `#FF5A36`, `#FFD23F`), Dusk Harbor (`#111622`, `#EFECE4`, `#6B93FF`, `#D4623A`), and Reading Room at Midnight (`#101216`, `#F2EFE7`, `#CF5A32`, `#DE7449`; retired brass and Motion Lab magenta hex tokens blocked).

| Story Type | Tier 1: Everyday & Ops (`tier1_everyday` / `tier1_exec`) | Tier 2: Technical (`tier2_tech`) | Tier 3: Builder (`tier3_builder`) |
| :--- | :--- | :--- | :--- |
| Workplace interruption / handoff | 15-sec Resume Card or If-X-Then-Y Micro-SOP | CLI / context state checkpointing | Durable checkpointers & compaction design |
| Frontier model release | Plain-English capability boundary & safe folder rule | Benchmarks (`*`) + pinned model strings | Price-performance frontier & eval routing |
| API / package deprecation | `"Will our daily tools change Monday morning?"` | Cutoff dates + CLI/gateway migration | Multi-provider fallback & test runner design |
| Security / CVE / supply chain | Zero-PII synthetic-data rule & folder hygiene | CVE/CVSS + credential/package remediation | Campaign-behavior defense & zero-trust MCP |

### Configuration B: Loxihart Operator Brief (isolated commercial B2B mode · `loxihart` lane)

See `references/loxihart-config.md`. Use only when explicitly requested for commercial Loxihart B2B client operations (`loxihart.com`, `help@loxihart.com`). Never title it `THE PROMPT`, and never mix commercial B2B offers into In the Abstrekkt.

## Pre-ship verification checklist

- [ ] All 5 VOC End-User Demand pillars verified: problem-first Tier 1 `Everyday & Ops`, 15-second situational Field Scaffold, strict Abstrekkt/Loxihart brand wall, `[ZERO-PII FIREWALL]`, and `[SKILL-PRESERVATION CHECK]`.
- [ ] Breaking weekly news items satisfy `effective_date >= TODAY - 14 days`, background specs pass the supersession gate, and Drive files pass the 3-level archive check.
- [ ] Zero retired `THE PROMPT`, former-employer domains, retired Motion Lab magenta, retired brass, or unfiled `LLC` strings.
- [ ] Every external figure carries a primary-source URL + `effective_date` (or explicit vendor-reported `*` / unverified feed qualifier in `Draft` mode), with zero `[TODO]`/`[TBD]` placeholders.
- [ ] Zero em-dashes, zero en-dashes, zero emoji icons, and `0` errors + `0` warnings on `slopcheck.py --scan`.

## CLAIMS / COUNTEREXAMPLE / CONTRADICTIONS

1. CLAIMS: `[SOURCED]` Knowledge workers lose 23 minutes and 15 seconds recovering from interruptions (Gloria Mark, UC Irvine), `51%` of U.S. adults skip chatbots (`54%` privacy, Pew Oct 9, 2026), `82%` of new supervisors lack formal training (CCL/CMI), and passive AI delegation degrades conceptual mastery (`arXiv:2601.20245v3`, Shen & Tamkin Nov 23, 2026; Autor et al. NBER 35720 Oct 2026). `[GENERATED]` Retitling Tier 1 to `Everyday & Ops` (`tier1_everyday`) and embedding 15-second Field Scaffolds, Zero-PII Firewalls, and Skill-Preservation Checks lifts End-User Demand alignment from `68/100` to `100/100`.
2. COUNTEREXAMPLE: Existing n8n brief generators and legacy tests emit `tier1_exec` and `templates/executive-issue.md`; keep `tier1_exec` and `templates/executive-issue.md` mapped as backward-compatible aliases to `Everyday & Ops` so automated pipelines never break.
3. CONTRADICTIONS: `!` Full print and web archive editions (`800-1,350` words in Tiers 2-3) vs Notion `Newsletter Drafts` compact email validator (`400-600` words per tier): support full multi-section blueprints for `.docx`, PDF, and `/newsletter` alongside `400-600` word compact dispatches inside `Newsletter Drafts`.
