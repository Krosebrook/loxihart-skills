"""Static contracts for the Markdown instructions consumed by the newsletter agent."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
draft = (ROOT / "workflows/draft.md").read_text(encoding="utf-8")
research = (ROOT / "workflows/research.md").read_text(encoding="utf-8")
skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
brand = (ROOT / "references/brand-guide.md").read_text(encoding="utf-8")


class NewsletterRouting(unittest.TestCase):
    def test_monthly_bypasses_weekly_steps(self):
        self.assertIn("Monthly: use Monthly Editions below for sections and lengths", draft)
        self.assertLess(draft.index("Monthly: use"), draft.index("templates/executive"))
        for tier, length in zip(("Executive", "Technical", "Builder"), (1200, 2000, 3000)):
            self.assertIn(f"{tier} Monthly (~{length} words)", draft)

    def test_focused_skips_intake_and_sweep(self):
        self.assertIn("skip intake and the category sweep", research)
        self.assertLess(research.index("skip intake"), research.index("Week [N] Intake"))
        self.assertIn("| `research [topic]`", skill)

    def test_weekly_templates_and_n8n_keys(self):
        for key in ("tier1_everyday", "tier1_exec", "tier2_tech", "tier3_builder"):
            self.assertIn(key, research)
            self.assertIn(key, skill)
        for tier in ("everyday-ops", "executive", "technical", "builder"):
            template = f"templates/{tier}-issue.md"
            self.assertIn(template, draft)
            self.assertTrue((ROOT / template).is_file())

    def test_voc_100_end_user_contracts(self):
        self.assertIn("Everyday & Ops", skill)
        self.assertIn("Interruption Resume Card", skill)
        self.assertIn("4-Color Index Card Triage", skill)
        self.assertIn("If-X-Then-Y Micro-SOP", skill)
        self.assertIn("[ZERO-PII FIREWALL]", skill)
        self.assertIn("[SKILL-PRESERVATION CHECK]", skill)
        self.assertNotIn("a Loxihart publication", brand)
        self.assertNotIn("#EC4899", brand)
        for rel in (
            "SKILL.md",
            "references/brand-guide.md",
            "references/content-categories.md",
            "references/loxihart-config.md",
            "templates/everyday-ops-issue.md",
            "templates/executive-issue.md",
            "templates/technical-issue.md",
            "templates/builder-issue.md",
            "workflows/research.md",
            "workflows/draft.md",
            "workflows/continuity.md",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"Em-dash found in {rel}")
            self.assertNotIn("\u2013", text, f"En-dash found in {rel}")


if __name__ == "__main__":
    unittest.main()
