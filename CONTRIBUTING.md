# Contributing to Loxihart Toolchest

Keep every first-party skill paired 1-for-1 between `plugins/<domain>/skills/<skill-id>/SKILL.md` and `portable/plugins/<domain>/skills/<skill-id>/SKILL.md`. Do not commit real client names, hostnames, emails, subnets, or API credentials; use placeholders such as `[CLIENT]`, `[PERSON]`, `[HOSTNAME]`, `[SUBNET]`, and `[EMAIL]`.

## Required local checks before opening a pull request

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B .github/scripts/check_repo.py all
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_personalize.py -v
```

## Repository rules

1. Branch from an up-to-date `main` and open a focused pull request back to `main`.
2. Verify `SKILL.md` YAML frontmatter `name` matches its parent directory name and `description` stays within 1,024 characters.
3. Keep `portable/plugins/*` skill files free of organization-specific defaults and include the `## First use in this task` reset instructions enforced by `.github/scripts/check_repo.py`.
4. Pin all GitHub Actions `uses:` steps in `.github/workflows/` to 40-character commit SHAs with least-privilege `permissions`.
