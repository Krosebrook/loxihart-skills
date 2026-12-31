# Technical Edition Template: Weekly (`tier2_tech`)

Use this structure for every Tier 2 Technical weekly edition of In the Abstrekkt (`750 to 950` words full archive / `430 to 580` words compact email, `~4 min` read). Built for platform engineers, AppSec reviewers, and runtime operators.

## Header Block

```text
> IN THE ABSTREKKT.
Abstrekkt Studio | Weekly Runtime, Benchmark & AppSec Brief
Week [N] | [Full Date] | Tier 2: Technical (~4 min read)
Pinned versions, CVE remediations, MCP boundary checks, and runnable CLI verification.
```

## [STAT OF THE WEEK]

Technical or security metric with measurement methodology, clickable primary URL, and `effective_date` (mark vendor-reported figures with `*`).

## [CONTINUITY CHECK · LAST WEEK WE SAID]

Dated callback (`Week [N-1] · [Date]`) updating a deprecation window, patch rollout, or SDK migration caveat.

## Section 1: Runtime, Package & Security Advisories (~300 words)

Two to three verified technical items covering affected versions, `CVE`/`CVSS` scores, cutoff dates, and `[STUDIO & BUILDER ANGLE]` remediation steps (`Platform Engineers`, `Security & AppSec`, `Runtime Operators`).

## Section 2: Model & Benchmark Updates Table

| Model | SWE-Bench | Context | In $/1M | Out $/1M | Task Horizon | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [Model] | [Score or `*`] | [Window] | [$] | [$] | [Horizon] | [Pinned / Preview / Sunset] |

## [DID YOU KNOW]

One empirical engineering or security finding with primary URL + `effective_date`.

## [OPERATOR SHORTCUT]

One deterministic CI, container-pinning, or `/context` hygiene check.

## [THIS WEEK IN ONE LINE]

Single-sentence technical synthesis (`<240` chars, zero em-dashes).

## [SKILL-PRESERVATION CHECK]

Require operators to predict expected version bounds or exit codes before executing generated shell checks (`Autor et al. NBER 35720`).

## [FREE THIS WEEK] + [ZERO-PII FIREWALL]

```bash
# ZERO-PII FIREWALL: Run locally; never paste live hostnames, private IPs, or bearer tokens into external model prompts.
[Runnable read-only CLI / jq / dpkg verification command]
```
