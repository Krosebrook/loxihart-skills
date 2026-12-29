# Draft Workflow

Triggered by: `draft week [N]`, `draft [tier]`, `special edition [topic]`

## Prerequisites

1. A primary-sourced research brief from `workflows/research.md`
2. Continuity ledger context from `workflows/continuity.md`
3. Edition cadence: weekly, monthly, or special

## Select the draft structure

For an explicitly requested commercial Loxihart Operator Brief, use the isolated B2B structure in `references/loxihart-config.md`. For In the Abstrekkt (`abstrekkt.com/newsletter`), route each requested tier:

- Weekly: follow Steps 2 to 4 below and the matching weekly template.
- Monthly: use Monthly Editions below for sections and lengths, apply tier writing rules and `references/brand-guide.md` tokens, then continue at Step 5.
- Special: use Special Editions below for event lead, length, and header, then continue at Step 5.

## Step 2: Top-Down Content Selection (`Builder -> Technical -> Everyday & Ops`)

Place the brand contract, continuity log, and Stage 1 research brief at the top of the prompt (`>= 4,096` static tokens triggers 95% implicit caching) and draft top-down so every tier shares one verified factual base:

1. Tier 3 Builder (`tier3_builder`) covers systems throughput, unit-economics routing, evaluation suites, zero-trust MCP posture, and `CLAIMS / COUNTEREXAMPLE / CONTRADICTIONS`.
2. Tier 2 Technical (`tier2_tech`) covers pinned model strings, the 7-column benchmark table (`*` on vendor-reported scores), `CVE`/`CVSS` patches, and runnable local CLI verification.
3. Tier 1 Everyday & Ops (`tier1_everyday`, legacy alias `tier1_exec`) covers problem-first frontline bottlenecks (23-minute interruption recovery, `"they showed me once"` micro-SOPs, conflicting boss priorities, quarterly scope evidence) plus one zero-habit `[15-SECOND FIELD SCAFFOLD]`.

## Step 3: Draft Each Tier From Verified Templates

For weekly editions, load the corresponding template:
- `templates/everyday-ops-issue.md` for Tier 1 (`templates/executive-issue.md` remains synced as the backward-compatible alias path)
- `templates/technical-issue.md` for Tier 2
- `templates/builder-issue.md` for Tier 3

### Mandatory guardrails across all three tiers

1. Zero-PII Firewall (`[ZERO-PII FIREWALL]`): Prepend the synthetic-placeholder rule (`[TASK_A]`, `[ROLE_B]`; zero customer PII, HR notes, hostnames, or credentials) inside every `[FREE THIS WEEK]` block.
2. Skill-Preservation Check (`[SKILL-PRESERVATION CHECK]`): Require a 1-sentence human hypothesis or expected-output prediction before running any prompt or CLI check, and preserve explicit permission to mark uncertain outputs `"Needs human check"`.
3. Strict Brand Wall and Zero Slop: Zero commercial B2B sales CTAs in In the Abstrekkt, zero `THE PROMPT` or `Abstrekkt LLC` strings, zero retired magenta or brass tokens, zero em-dashes or en-dashes, and `0/0` on `slopcheck.py --scan`.

## Step 4: Verify All Eleven Retention and Safety Blocks

Check against `references/brand-guide.md`:
- [ ] Reading time estimate (`~2 min`, `~4 min`, `~6 min`)
- [ ] `[15-SECOND FIELD SCAFFOLD]` (Tier 1 & `/newsletter` route)
- [ ] `[STAT OF THE WEEK]` with primary URL + `effective_date`
- [ ] `[CONTINUITY CHECK · LAST WEEK WE SAID]` dated callback
- [ ] `[STUDIO & BUILDER ANGLE]` on major items
- [ ] `[QUOTE OF THE WEEK]` / `[THIS WEEK IN ONE LINE]`
- [ ] Inline primary citations (`*` on vendor-reported scores)
- [ ] `[DID YOU KNOW]`
- [ ] `[OPERATOR SHORTCUT]`
- [ ] `[SKILL-PRESERVATION CHECK]`
- [ ] `[FREE THIS WEEK]` with `[ZERO-PII FIREWALL]`

## Step 5: Format and Hold in `PAUSED` Review

Save weekly files as `InTheAbstrekkt_Wk[N]_[Tier].{md,html,docx,pdf}` and hold Notion `Newsletter Drafts` items in `PAUSED` (`Status: "Draft"`) with a 5-field approval card until human sign-off (`SIGNED · sha256:<8-hex>`).

## Special Editions

- Same 3-tier structure leading with the breaking release, `CVSS 8.0+` advisory, or policy ruling
- Everyday & Ops (Executive alias) `300-400` words; Technical `500-600` words; Builder `800-1,000` words

## Monthly Editions

- Executive Monthly (~1200 words) / Everyday & Ops Monthly (~1200 words): Problem-First Month in Review, 15-Second Field Scaffold Pack, Plain-English Capability Shifts, Team Boundary Q&A, Decisions for Next Month
- Technical Monthly (~2000 words): TL;DR, 7-Column Model Comparison Table, Runtime & SDK Changes, Security & CVE Digest, MCP Posture, Action Items, Watch Next Month
- Builder Monthly (~3000 words): TL;DR, Unit-Economics & Caching Matrix, Throughput Verification Analysis, Zero-Trust MCP Architecture, Studio & Builder Angles, 90-180 Day Radar, Provenance Footer
