# Continuity Workflow

Triggered by: `continuity update`, or automatically at the end of every Stage 2 draft cycle

## Purpose

The `[CONTINUITY CHECK · LAST WEEK WE SAID]` block proves that In the Abstrekkt tracks forecasts, deprecations, and workplace experiments over time instead of repeating vendor press releases. It also prevents repeating the same headline statistic within a rolling 4-week window.

## Continuity ledger format

```markdown
# In the Abstrekkt: Continuity Ledger
Last updated: Week [N] ([YYYY-MM-DD])

## Prior Edition Claims & Forecast Status

### Tier 1: Everyday & Ops (`tier1_everyday` / `tier1_exec`)
- (Week [N-1] · [YYYY-MM-DD]) [Claim or workplace scaffold outcome] | Status: [Confirmed / Stalled / Corrected] | Primary URL: [URL]

### Tier 2: Technical (`tier2_tech`)
- (Week [N-1] · [YYYY-MM-DD]) [Deprecation cutoff, CVE patch, or SDK migration] | Status: [Confirmed / Updated] | Primary URL: [URL]

### Tier 3: Builder (`tier3_builder`)
- (Week [N-1] · [YYYY-MM-DD]) [Architectural or unit-economics thesis] | Status: [Confirmed / Counterexample logged] | Primary URL: [URL]

## Rolling 4-Week Stat Deduplication Log
- Week [N]: [Stat summary + source]
- Week [N-1]: [Stat summary + source]
```
