# Continuity Workflow

Triggered by: `continuity update`, or automatically at the end of every draft cycle

## Purpose

The "Last Week We Said..." callback is the newsletter's trust signal. It shows readers that
In the Abstrekkt tracks AI developments over time instead of reacting to headlines.

## The Continuity Log

A structured document stored in the Claude Project knowledge base. Kyle replaces it weekly
with the block generated at the end of each draft cycle (about 30 seconds of work).

1. **End of each draft cycle:** generate a `continuity-update.md` block
2. **Kyle:** paste it into project knowledge, replacing the previous version
3. **Next session:** read the log at the start of research or draft mode

## Continuity Log Format

```markdown
# In the Abstrekkt: Continuity Log
Last updated: Week [N], [Date]

## Last Week's Key Claims

### Executive Edition
- [Claim] : Source: [URL]

### Technical Edition
- [Claim] : Source: [URL]

### Builder Edition
- [Claim] : Source: [URL]

## Running Story Threads

### [Thread Name] (Status: Active / Watching / Resolved)
- **Started:** Week [N]
- **Last covered:** Week [N]
- **Current angle:** [1-2 sentences]
- **Key sources:** [URLs]
- **Next trigger:** [what makes it worth covering again]

## Talking Points: Active
- **"[Question]"** : "[Our answer]" (First issued: Week [N])

## Stats Previously Cited
- [Stat] : Source: [URL] : Used in: Week [N], [Tier]

## Corrections & Updates
- Week [N]: [What we said] -> [What actually happened]

## "Did You Know?" Facts Used
- Week [N]: [Fact]

## "I Wish a Veteran Told Me" Tips Used (Executive only)
- Week [N]: [Tip]

## "Free This Week" Deliverables Used
- Week [N]: [Executive: prompt | Technical: snippet | Builder: template] : Topic: [topic]
```

## Using the Log in Drafts

### "Last Week We Said..." Callback

> **Last Week We Said...** [specific claim]. This week: [update with source].

Write one per tier, at the depth of that tier.

### Running Threads

Connect explicitly: "This is the third week of the [thread] story. Here's what changed..."

### Talking Point Consistency

Before drafting new talking points, check the log. Reuse an active point verbatim, or
update it openly: "Updated from last week: we said X; now we say Y because Z changed."
Never quietly contradict a previous point.

## Generating the Update

At the end of every draft cycle:
1. Extract all claims across the three tiers with source URLs
2. Identify new or updated threads
3. List talking points issued
4. Note stats used
5. Note corrections
6. Log the Did You Know fact, Veteran tip, and Free This Week deliverables

## When the Log Is Missing

1. Ask Kyle for the log or last week's edition
2. If he provides the edition, extract continuity inline
3. Otherwise draft without callbacks and insert
   `[CONTINUITY: no previous edition context. Callback skipped.]`
4. Still generate a fresh update at the end

## Corrections Protocol

1. Log it under Corrections
2. Address it in the next edition:
   - Executive: "A quick correction from last week: we said X. The accurate picture is Y."
   - Technical: "Correction: [claim] was inaccurate. The correct [value] is [value]."
   - Builder: "Correction: [claim]. Updated read: [correction with source]."
3. Never silently change a position.
