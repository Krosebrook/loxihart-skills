# Changelog

All notable changes to this marketplace are documented here. Versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `loxihart-engineering-full` (1.1.0) in the marketplace: the full engineering edition from `plugins/loxihart-engineering`, for people who want the reference files and templates. The compact `loxihart-engineering` entry is unchanged and stays the default.
- `debug-like-expert` reference files (mindset, investigation, hypothesis testing, verification, when to research), with the MIT notice of the project they come from, and `kyle-vibe-coding` code templates.
- Draft `loxihart-agent-kit` (0.1.0-draft) in `plugins/` with portable counterparts in `portable/plugins/`: six governed skills (field-touch log, owner-story site copy, untrusted-input checks with a local stdlib guard script and 142 tests, skill performance review, swarm dispatch approvals, small-business incident playbooks). The portable kit is now listed in the marketplace, so its six skills appear in exports. CI runs the guard tests.

### Changed
- `loxihart-engineering` 1.1.0 (full edition). Merged newer text into `administering-supabase`, `debug-like-expert`, `engineering-staff-workflows`, `kyle-vibe-coding`, `managing-credential-lifecycle` and `writing-shell-scripts`. No skill was added, removed or renamed.
- Refreshed dated facts against the makers' docs on 2027-01-01: Claude model IDs and prices, OpenAI and Gemini model IDs, Supabase API keys, egress and log retention, Vercel Pro allowances, n8n publishing and version history, INP in place of FID.
- `operating-n8n-production` and `instrumenting-production-stack` check which connectors the session has instead of stating a fixed connection status. Project refs and host names are now placeholders.
- `task-decomposition` (`loxihart-ai` 1.0.1) points to `engineering-staff-workflows` instead of a skill that does not exist.
- `scripts/personalize.py` now lists only portable plugins that the marketplace lists, so draft plugins in `portable/plugins/` stay out of exports. A source counts only when its raw string is `./portable/plugins/<name>` (with an optional single trailing slash); path-normalization aliases (bare, `/./`, `//`, trailing `//`, backslashes), git, URL, or missing sources are skipped instead of crashing.
- Pruned ten merged branches on 2026-12-13, leaving `main` as the only permanent branch. See the [branch workflow](README.md#branch-workflow) for post-merge cleanup.
- SKILL.md frontmatter now follows the Agent Skills spec: `version` (45 skills) and `compatible-with` (2) moved under `metadata` as strings, 3 existing non-string `metadata` values became strings, and one `when_to_use` was folded into its description, so claude.ai uploads accept them. `package_skill.py` reads the version from `metadata.version` when no top-level `version` is set.
- `LICENSE` is now a standard MIT text so GitHub can detect it as MIT. The note that it applies to everything outside `vendor/` (which carries its own license) moved to the README License section. README now describes the marketplace as 6 first-party plugins (105 skills, including draft `loxihart-agent-kit`) plus `tonone`.

### Fixed
- `hardening-client-side-keys` worker: the output cap ignored OpenAI's `max_completion_tokens`, so a request could pass the limit. The cap now checks both names, requires a limit, refuses alternate spellings and multiple answers, and fails closed if it is misconfigured, with tests. Requests without a client IP are now rate limited too. Callers that send no limit get a 400. Dropped the obsolete prompt-caching beta header and the shut-down model IDs.
- `operating-n8n-production`: an Error Trigger workflow covers only workflows that select it in their settings, and it must be published. The old steps said it covered the whole instance.
- `loxihart-agent-kit` guard script, from the PR 19, PR 22, PR 23, PR 27 and follow-up reviews: downloads or deletes hidden in double-quoted commit messages or search patterns, backticks (including inside `case` patterns), `eval` (also behind `command` or `builtin`), `env -S` and `--split-string` (including continuing `env` option parsing and deep repeated `-S` / `--split-string` chains with no drop cap), `|&` and grouped shells after a download, `find -execdir`, `timeout -s`/`-k`, interpreters and downloaders/removers given by path (including quoted paths containing parentheses and unparenthesized paths up to 200 characters) or behind `env` options, attached `curl` upload options, `case` arm and `shell -c` scanning (gated on command position, skipping shell value-taking options such as `-O`, and iterating without depth or rewalk caps), commands built at run time, and instructions hidden in invisible Unicode tag characters are now caught; stdin is never read past 1,024,000 bytes, and long runs of options, `$(`, `case`, or `bash -c` no longer slow the check quadratically. Skill text: tighter approval, logging and evidence rules in all six skills, including scoping the swarm ceiling rule to non-read Change calls.

## [1.0.0] - 2026-10-14

### Added
- Marketplace with five first-party plugins: `loxihart-ops`, `loxihart-ai`, `loxihart-engineering`, `loxihart-design`, `loxihart-business` (98 skills), plus `tonone` (MIT).
- CI workflow (`.github/workflows/validate.yml`): `claude plugin validate --strict`, frontmatter and relative-link checks, gitleaks, and a hashed denylist scan.
- Fail-fast guard in `Invoke-DeploymentValidation.ps1` that refuses to run while `[CLIENT]`, `[SUBNET]` or `[HOSTNAME]` placeholders are unset; new self-tests for the guard.

### Changed
- Content was rebranded and scrubbed of client-specific details; environment-specific values are now placeholders (`[CLIENT]`, `[PERSON]`, `[HOSTNAME]`, `[SUBNET]`, ...). Repository history was rewritten accordingly.
- Client-specific service-desk files renamed to generic names (`references/client-profile.md`, `scripts/client-endpoint-check.ps1`).
- Skill descriptions now state explicit "Use when ..." triggers.

### Fixed
- Broken relative links to reference files that were never bundled (create-subagents, debug-like-expert, kyle-vibe-coding, loxihart-data-analyst, create-meta-prompts).
- Self-test regex in `Invoke-DeploymentValidation.ps1` now escapes the literal `[CLIENT]\user` value; self-test no longer crashes under StrictMode when no log file is set.

### Known future work
- Several SKILL.md bodies exceed 10 KB (for example instrumenting-production-stack, instrumenting-agent-telemetry, producing-video-content); move detail into `references/`.
- Clarify trigger boundaries between overlapping skills (ai-agents-workflow / orchestrating-ai-agents / create-subagents; instrumenting-agent-telemetry / instrumenting-production-stack).
