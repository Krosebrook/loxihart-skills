"""Static contracts for the Markdown instructions consumed by the newsletter agent."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
draft = (ROOT / "workflows/draft.md").read_text()
research = (ROOT / "workflows/research.md").read_text()
skill = (ROOT / "SKILL.md").read_text()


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
        for key, tier in zip(("tier1_exec", "tier2_tech", "tier3_builder"),
                             ("executive", "technical", "builder")):
            self.assertIn(key, research)
            self.assertIn(key, skill)
            template = f"templates/{tier}-issue.md"
            self.assertIn(template, draft)
            self.assertTrue((ROOT / template).is_file())
