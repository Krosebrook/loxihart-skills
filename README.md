# Loxihart Toolchest · Skill Foundry

[![Validate](https://github.com/Krosebrook/loxihart-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Krosebrook/loxihart-skills/actions/workflows/validate.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-026BD2)](LICENSE)


<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/architecture-light.svg">
  <img alt="Loxihart Toolchest architecture diagram" src="assets/architecture-dark.svg" width="100%">
</picture>

> **Not a developer? Using Claude in your browser or desktop app?** Most packs in this repository are built for operators and engineers. For beginner-friendly, 1-click `.zip` downloads (including `using-fart-prompt.zip`), start with the [7-Day Claude Duet Quick-Start](https://krosebrook.github.io/duet.html) or open the [GUI guide](access/GUI.md).

## Choose your interface

| Interface | Where you work | First step |
| --- | --- | --- |
| [GUI guide](access/GUI.md) | Web browser, desktop app, mobile app or IDE panel | Upload a 1-click `.zip` skill or open a portable `SKILL.md`. |
| [CLI guide](access/CLI.md) | Local terminal, IDE terminal or remote shell | Run the optional Python interview to export a ZIP. |

The builder runs on the machine with Python 3.10+. It writes a ZIP there only after confirmation. The destination assistant can be on another device. The portable edition includes no plugins, hooks or MCP servers in the exported ZIP.

## Optional local interview

Run `python3 scripts/personalize.py` with Python 3.10+ to list IDs. For example, run `python3 scripts/personalize.py operating-loxihart-service-desk`. Choose the destination assistant, interface, client, device, runtime, guidance level, output and tools. Enter skips, q cancels. Only y writes a new ZIP with one SKILL.md and its license. No upload, installation or network access. Host choice is context only. Extract and review before importing into a compatible host. Remove the previous copy before switching editions to avoid duplicate triggers. Rebuild from the original to change saved choices. Reset within chat ignores them for that task only.

## First use

The six first-party marketplace installs now use portable/plugins. These 105 compact text workflows keep skill IDs, with no bundled scripts, brand assets or client profiles. The original detailed playbooks under plugins are historical, environment-specific sources. Do not install them as universal defaults. Vendored packages are separate and unchanged.

Try "Set this up for my workflow" with a specific task. Answer only what matters, say "skip" for a generic draft, or "reset setup" to start over. Answers stay in the task instructions. Host chat retention still applies. No automatic account sync or profile storage.

> Loxihart Suite: `Loxihart Toolchest` (`loxihart-toolchest`) · Architectural Role: Skill Foundry · Lexicon: *Toolchest*
> Purpose: Claude Code plugin marketplace housing 105 Loxihart ops, AI, engineering, design, business and agent-kit skills.

Claude Code marketplace of Loxihart skills, grouped by domain: 6 plugins plus vendored tonone.

```
/plugin marketplace add Krosebrook/loxihart-skills
/plugin install loxihart-ops@loxihart-skills
```

| Plugin | Skills | Description |
|---|---|---|
| loxihart-agent-kit (0.1.0-draft) | 6 | Governed agent workflows for small businesses: touch log, owner-story pages, untrusted-input checks, skill reviews, swarm approvals, incident playbooks. |
| loxihart-ai | 37 | Loxihart AI enablement, solution architecture, agent building, and leadership communication. |
| loxihart-business | 14 | Business operations, marketing, content, and digital product launches. |
| loxihart-design | 19 | UI/UX, design systems, frontend execution, and interface review. |
| loxihart-engineering | 22 | Engineering workflows: debugging, testing, refactoring, scripts, stack operations. |
| loxihart-ops | 7 | Loxihart service desk, endpoint imaging, and knowledge-base operations. |
| tonone (vendor, MIT, third-party) | 189 skills + 100 agents | Vendored snapshot; catalog trimmed to locally present plugins. See [NOTICE.md](NOTICE.md) and [vendor/tonone/LOXIHART-PATCHES.md](vendor/tonone/LOXIHART-PATCHES.md) |

## Skills

### loxihart-agent-kit
- `checking-untrusted-inputs`
- `governing-swarm-dispatch`
- `logging-field-touches`
- `reviewing-skill-performance`
- `running-incident-playbooks`
- `writing-owner-story-pages`

### loxihart-ai
- `ai-agents-workflow`
- `ai-solution-architecture`
- `applying-adversarial-review`
- `auditing-agent-security`
- `auditing-cross-lane-routine-artifacts`
- `avoiding-ai-slop`
- `briefing-loxihart-leadership`
- `building-langgraph-agents`
- `capturing-meeting-intelligence`
- `coaching-colleagues-on-ai`
- `correcting-ai-generated-content`
- `create-meta-prompts`
- `create-subagents`
- `deep-research-lcot`
- `designing-hitl-workflows`
- `designing-research-surveys`
- `developing-skills`
- `enabling-ai-solutions`
- `enforcing-output-formats`
- `evaluating-ai-agents`
- `facilitating-ai-workshops`
- `loxihart-agent-stack-v199`
- `generating-audience-tier-reports`
- `instrumenting-agent-telemetry`
- `loxihart-ai-enablement-pm`
- `loxihart-data-analyst`
- `managing-agent-context`
- `orchestrating-ai-agents`
- `packaging-skills`
- `producing-ai-newsletter`
- `reminding-skill-usage`
- `roi-calculator-building`
- `running-drive-automation`
- `scoping-ai-engagements`
- `task-decomposition`
- `use-case-discovery`
- `using-fart-prompt`

### loxihart-business
- `drafting-multi-format-content`
- `generating-social-posts`
- `launching-digital-products`
- `managing-community-presence`
- `managing-loxihart-contracts`
- `managing-loxihart-finances`
- `managing-loxihart-pipeline`
- `operating-loxihart-marketing-crew`
- `operating-shopify-store`
- `producing-video-content`
- `publishing-optimized-content`
- `researching-content-opportunities`
- `scripting-heygen-content`
- `shipping-branded-essay-series`

### loxihart-design
- `advanced-ux-patterns`
- `auditing-cross-app-experiences`
- `advanced-visual-design`
- `applying-web-design-standards`
- `building-loxihart-live-artifacts`
- `building-parallax-scroll-effects`
- `compiling-brand-design-systems`
- `design-system-builder`
- `designing-abstrekkt-systems`
- `elite-ui-design`
- `executing-branded-frontends`
- `frontend-design`
- `managing-design-briefs`
- `producing-graphics`
- `professional-web-design`
- `prototyping-testing`
- `purging-icon-slop`
- `shipping-cowork-live-artifacts`
- `ui-component-library`

### loxihart-engineering
- `administering-supabase`
- `auditing-logic`
- `code-auditor`
- `code-transfer`
- `debug-like-expert`
- `engineering-patterns`
- `engineering-staff-workflows`
- `fixing-tests`
- `generating-build-specs`
- `governing-stack-costs`
- `hardening-client-side-keys`
- `implementing-review-feedback`
- `instrumenting-production-stack`
- `kyle-vibe-coding`
- `managing-credential-lifecycle`
- `operating-n8n-production`
- `organizing-projects`
- `project-bootstrapper`
- `refactoring-code`
- `sparc-methodology-coach`
- `workflow-automation`
- `writing-shell-scripts`

### loxihart-ops
- `building-kb-pipelines`
- `generating-kb-articles`
- `imaging-loxihart-endpoints`
- `kb-screenshot-automator`
- `operating-loxihart-service-desk`
- `unifying-service-desk`
- `writing-workflow-tutorials`

## Placeholders

Client names, people, hostnames, subnets, emails, and compliance specifics were replaced with `[CLIENT]`, `[PERSON]`, `[HOSTNAME]`, `[SUBNET]`, `[EMAIL]`, `[COMPLIANCE FRAMEWORK]`. Fill them in locally; never commit real values. Some client-branded binary templates and logos were removed and are not bundled.

The ops skills (`operating-loxihart-service-desk`, `imaging-loxihart-endpoints`, and related) are effectively **templates**: configure the placeholders for your environment before use. `Invoke-DeploymentValidation.ps1` refuses to run until `[CLIENT]`, `[SUBNET]` and `[HOSTNAME]` are set.

## Branch workflow

`main` is the only permanent branch. Start each change from an up-to-date `main` and open a pull request back to it.

After merging, check that the source branch has no newer commits and no open pull requests depend on it. If the branch still exists, use **Delete branch** on the merged pull request. Run `git fetch --prune origin` to clear stale remote-tracking references locally.

## License

This repository is released under the MIT License. See [LICENSE](LICENSE). That license applies to everything outside `vendor/`, which carries its own license. `vendor/tonone` is third-party MIT-licensed software; see [NOTICE.md](NOTICE.md) and `vendor/tonone/LICENSE`.
