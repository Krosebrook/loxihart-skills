# Loxihart Toolchest · Skill Library

[![Validate](https://github.com/Krosebrook/loxihart-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Krosebrook/loxihart-skills/actions/workflows/validate.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-026BD2)](LICENSE)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/architecture-light.svg">
  <img alt="Loxihart Toolchest architecture diagram" src="assets/architecture-dark.svg" width="100%">
</picture>

A library of 105 reusable instruction packs for operators and small-business builders. Instead of re-explaining your standards to AI in every new chat, you load one focused pack for the job in front of you.

## What this helps you do

- Business and operations: draft client briefs, prep meetings, organize service-desk workflows, plan launches, and check written work for clarity.
- AI and engineering: design reliable AI workflows, review security setups, debug tests, and structure projects cleanly.
- Design and web: build accessible interfaces and keep visual styles consistent.

## Is this safe and up to date?

- Plain-text workflows by default: the six first-party packs install compact text instructions from `portable/plugins/` with no bundled scripts or private client profiles. The optional `loxihart-engineering-full` adds reference files, templates and example scripts.
- Sensitive fields scrubbed: real client names, hostnames, emails or internal network details are replaced with clear placeholders like `[CLIENT]` and `[EMAIL]`.
- Verified in December 2026: checked on every push by automated schema, secret-scanning (`gitleaks`), and guard tests.

## How to start (no coding required)

If you use Claude in your browser or desktop app and want simpler everyday starter files first, begin with the [7-Day Claude Duet Quick-Start](https://krosebrook.github.io/duet.html) or follow the [GUI guide](access/GUI.md) to upload a single `.zip` pack.

## Under the hood (for developers)

### Interfaces and optional local personalizer

| Interface | Where you work | First step |
| --- | --- | --- |
| [GUI guide](access/GUI.md) | Web browser, desktop app, mobile app or IDE panel | Upload a 1-click `.zip` skill or open a portable `SKILL.md`. |
| [CLI guide](access/CLI.md) | Local terminal, IDE terminal or remote shell | Install via Claude Code or run `scripts/personalize.py`. |

Run `python3 scripts/personalize.py` (Python 3.10+) to list skill IDs and export a tailored single-skill ZIP after confirmation (no network upload or auto-install).

Documentation: [GUI guide](access/GUI.md) · [CLI guide](access/CLI.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md) · [Notice](NOTICE.md)

### Claude Code marketplace install

```text
/plugin marketplace add Krosebrook/loxihart-skills
/plugin install loxihart-ops@loxihart-skills
```

`.claude-plugin/marketplace.json` installs the GUI-safe portable mirrors under `portable/plugins/*` (`2.0.0-rc.1` across the five general-availability domain packs and `0.1.0-draft` for `loxihart-agent-kit`), paired 1-for-1 with the full authoring manifests under `plugins/*`.

One full edition is also listed: `loxihart-engineering-full` installs `plugins/loxihart-engineering` with its reference files, templates and example scripts. Read those before you run them. Install it or `loxihart-engineering`, not both.

| Plugin | Skills | Description |
|---|---|---|
| `loxihart-agent-kit` (0.1.0-draft) | 6 | Governed agent workflows for small businesses: touch log, owner-story pages, untrusted-input checks, skill reviews, swarm approvals, incident playbooks. |
| `loxihart-ai` | 37 | AI enablement, solution architecture, agent building, and leadership communication. |
| `loxihart-business` | 14 | Business operations, marketing, content or digital product launches. |
| `loxihart-design` | 19 | UI/UX, design systems, frontend execution, and interface review. |
| `loxihart-engineering` | 22 | Engineering workflows: debugging, testing, refactoring, scripts, stack operations. |
| `loxihart-engineering-full` (1.1.0) | 22 | The same engineering skills in full, with reference files, templates and examples. Install this or `loxihart-engineering`, not both. |
| `loxihart-ops` | 7 | Service desk, endpoint imaging, and knowledge-base operations. |
| `tonone` (MIT) | agent and skill pack | Kept separate from first-party defaults. License: [vendor/tonone/LICENSE](vendor/tonone/LICENSE). |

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

Client names, people, hostnames, subnets, emails or compliance specifics were replaced with `[CLIENT]`, `[PERSON]`, `[HOSTNAME]`, `[SUBNET]`, `[EMAIL]`, `[COMPLIANCE FRAMEWORK]`. Fill them in locally; never commit real values. Some client-branded binary templates and logos were removed and are not bundled.

The ops skills (`operating-loxihart-service-desk`, `imaging-loxihart-endpoints`, and related) are effectively **templates**: configure the placeholders for your environment before use. `Invoke-DeploymentValidation.ps1` refuses to run until `[CLIENT]`, `[SUBNET]` and `[HOSTNAME]` are set.

## Branch workflow

`main` is the only permanent branch. Start each change from an up-to-date `main` and open a pull request back to it.

After merging, check that the source branch has no newer commits and no open pull requests depend on it. If the branch still exists, use **Delete branch** on the merged pull request. Run `git fetch --prune origin` to clear stale remote-tracking references locally.

## License

This repository is released under the MIT License. See [LICENSE](LICENSE). That license applies to everything outside `vendor/`, which carries its own license. See [NOTICE.md](NOTICE.md) and `vendor/tonone/LICENSE`.

<!-- Claude review smoke test: this line exists only to trigger the claude-review workflow. Close this PR without merging. -->
