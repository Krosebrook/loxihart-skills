# Technical Edition Template: Weekly

Use this section structure for every Technical weekly edition. Readers scan; keep it tight.

---

## Header Block

```
> IN THE ABSTREKKT_
a Loxihart publication | Your weekly AI intelligence brief
Week [N] | [Full Date]
Tools, APIs, benchmarks, and action items for the people who run the stack.
Reading time: ~4 minutes
```

HTML email: TECHNICAL badge (cyan). Blog: `# > In the Abstrekkt: Week [N] (Technical)`.

---

## Stat of the Week

Technical metric with the benchmark or measurement name and source URL.

## Last Week We Said...

Callback with status: "Migrate off X before [date]. Status: [update]."

---

## Section 1: This Week in AI Tools (~250 words)

Tool and platform changes with version numbers, release dates, and links. One short
paragraph or bullet group per tool.

## Section 2: Model & Benchmark Updates (~200 words)

| Model | Benchmark | Context | Input $/1M | Status |
|-------|-----------|---------|------------|--------|
| [model] | [score] | [tokens] | [$] | [GA / preview / deprecated] |

One line of interpretation under the table.

## Section 3: Security & Compliance (~100 words)

Advisories with severity (Critical / High / Medium / Low), affected versions, and the fix.

## Did You Know?

1-2 sentence technical fact.

## Section 4: MCP & Integration Ecosystem (~100 words)

New or changed MCP servers, connectors, and automation platform nodes (n8n, Make, Zapier):
what to test and known gotchas.

## Section 5: Action Items (~100 words)

Numbered, specific, executable without more research:
1. **ACTION REQUIRED:** [deprecation] before [date]. Switch to [replacement].
2. Test [tool/feature] against [use case].

## Shareable One-Liner

One precise technical sentence.

## Section 6: Watch Next Week (~50 words)

Upcoming deprecations, releases, and maintenance windows.

---

## Free This Week (MANDATORY)

A working code snippet, API example, config, or CLI command tied to the lead story, in a
fenced code block, with one line on what it does and where it was tested. Log it in the
continuity file.

---

## Sign-Off

```
Kyle Rosebrook, Loxihart
Reply with what broke, what worked, or what you want covered next week.
```

---

## Word Count Target

Weekly ~800 words; Monthly ~2000 words.

## Voice Checklist

- [ ] Would the person who runs the stack find this immediately useful?
- [ ] Version numbers and deprecation dates on every tool change?
- [ ] Benchmark table current and complete?
- [ ] Action items specific enough to execute?
- [ ] Any filler? (Remove it)
- [ ] Security items severity-rated?
- [ ] Free This Week snippet actually runs?
- [ ] Does the header say "In the Abstrekkt", not a generic title?
