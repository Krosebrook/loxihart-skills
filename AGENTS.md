# AGENTS.md

Operating instructions for coding agents and PR reviewers working in `Krosebrook/loxihart-skills`.

## Repository Overview

- Library of 105 reusable instruction packs across six first-party plugins (`loxihart-agent-kit` at `0.1.0-draft`, `loxihart-ai`, `loxihart-business`, `loxihart-design`, `loxihart-engineering`, `loxihart-ops`) plus vendored `tonone` (MIT).
- `.claude-plugin/marketplace.json` points to the GUI-safe portable mirrors under `portable/plugins/*`, paired 1-for-1 with full authoring manifests under `plugins/*`.
- Key directories: `plugins/`, `portable/plugins/`, `scripts/` (`personalize.py`, `test_personalize.py`), `access/`, `assets/`, `vendor/tonone/`, `.claude/`, `.claude-plugin/`, `.github/`.

## Build and Validation Commands

Match `.github/workflows/validate.yml` (Node 22, Python 3.12):

```bash
bash .github/scripts/install_claude_cli.sh
bash .github/scripts/validate_plugins.sh
python3 -B scripts/test_personalize.py
(cd plugins/loxihart-agent-kit/skills/checking-untrusted-inputs && python3 -I -m unittest discover -s tests -p 'test_*.py')
python3 .github/scripts/check_repo.py frontmatter
python3 .github/scripts/check_repo.py links
python3 .github/scripts/check_repo.py denylist
python3 .github/scripts/check_repo.py denylist --history
```

CI also runs `gitleaks` (`8.21.2`, SHA-256 verified) with `gitleaks git --redact --no-banner -v .`.

## Separation of Duties

- **Coding agents**: Work on a feature/chore branch and open **draft PRs only**. Never push directly to `main` and never merge your own PR.
- **PR reviewers**: Read-only / comment-only. Report confirmed findings inline without pushing commits or editing branches.

## Do-Not-Touch Boundaries

- Do **not** modify `.github/workflows/validate.yml`, `.github/workflows/claude-review.yml`, or `.github/workflows/cli-canary.yml` unless explicitly requested.
- Do **not** modify `.claude/review-rules.md` or `.gitleaksignore` to weaken review or secret-scanning gates.
- Do **not** alter `vendor/tonone/` licensing or mix vendored files into first-party defaults.
- Scrub sensitive fields to placeholders (`[CLIENT]`, `[EMAIL]`).

## Security and Cost Baseline

- Zero hardcoded secrets, tokens, or personal data.
- Zero unrequested paid API keys; maintain a $0/month baseline for local development and CI validation. (`claude-review.yml` skips cleanly when no repo secret is set.)
