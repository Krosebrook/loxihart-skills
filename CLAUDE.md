# CLAUDE.md

See [AGENTS.md](AGENTS.md) for full repository rules, layout, and separation of duties.

## Quick Verification

Run before opening a draft PR (matching `.github/workflows/validate.yml`):

```bash
bash .github/scripts/validate_plugins.sh
python3 -B scripts/test_personalize.py
(cd plugins/loxihart-agent-kit/skills/checking-untrusted-inputs && python3 -I -m unittest discover -s tests -p 'test_*.py')
python3 .github/scripts/check_repo.py frontmatter
python3 .github/scripts/check_repo.py links
python3 .github/scripts/check_repo.py denylist
```

## Working Rules

- Work on a branch and open **draft PRs only**; never push directly to `main`.
- PR reviews (including `claude-review.yml`) are read/comment-only.
- Keep `plugins/*` and `portable/plugins/*` aligned when changing first-party skills.
- Do not modify existing workflows (`.github/workflows/*`), `.claude/review-rules.md`, or `.gitleaksignore` without explicit instruction.
- No hardcoded secrets, no unrequested paid API keys, $0/month baseline.
