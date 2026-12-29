import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
import personalize as app


class Personalization(unittest.TestCase):
    @patch("builtins.print")
    def test_answers(self, _):
        ask = lambda values: app.interview(lambda prompt: next(values))
        self.assertIsNone(ask(iter(["q"])))
        self.assertEqual(ask(iter([""] * len(app.QUESTIONS))), {})
        answers = ask(iter(["invalid", "2", "1", "1", "2", "1", "", "1", "1"]))
        self.assertEqual(list(answers.values()), ["ChatGPT", "GUI", "Web browser", "Phone", "Text only", "Checklist", "No connectors"])
        remote = ask(iter(["3", "2", "4", "1", "4", "", "", ""]))
        self.assertEqual(list(remote.values()), ["Codex", "CLI", "IDE or editor", "Desktop or laptop", "Remote workspace"])

    def test_catalog_lists_released_plugins_only(self):
        catalog = app.skill_catalog()
        self.assertTrue(catalog)
        self.assertTrue(app.released())
        self.assertTrue(all(p.parents[2].name in app.released() for p in catalog.values()))
        unreleased = {p.name for p in app.ROOT.iterdir() if p.is_dir()} - app.released()
        self.assertFalse(any(p.parents[2].name in unreleased for p in catalog.values()))


    def test_released_follows_the_marketplace_not_the_folder(self):
        # Expected names are written here, not taken from released(), so a wrong release rule fails.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".claude-plugin").mkdir()
            for name in ("listed", "trailing", "draft", "lookalike", "bare", "dotted", "doubled", "doubletrail"):
                skill = root / "portable/plugins" / name / "skills" / f"demo-{name}"
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text("x", encoding="utf-8")
            (root / ".claude-plugin/marketplace.json").write_text(json.dumps({"plugins": [
                {"name": "listed", "source": "./portable/plugins/listed"},
                {"name": "trailing", "source": "./portable/plugins/trailing/"},
                {"name": "lookalike", "source": "./notportable/plugins/lookalike"},
                {"name": "bare", "source": "portable/plugins/bare"},
                {"name": "dotted", "source": "./portable/plugins/./dotted"},
                {"name": "doubled", "source": "./portable//plugins/doubled"},
                {"name": "doubletrail", "source": "./portable/plugins/doubletrail//"},
                {"name": "dot", "source": "./portable/plugins/."},
                {"name": "dotdot", "source": "./portable/plugins/.."},
                {"name": "empty", "source": "./portable/plugins/"},
                {"name": "backslash", "source": "./portable/plugins/back\\slash"},
                {"name": "nested", "source": "./portable/plugins/draft/extra"},
                {"name": "remote", "source": {"source": "github", "repo": "example/remote"}},
                {"name": "nosource"},
            ]}), encoding="utf-8")
            with patch.object(app, "ROOT", root / "portable/plugins"):
                self.assertEqual(app.released(), {"listed", "trailing"})
                self.assertEqual({p.parents[2].name for p in app.skill_catalog().values()}, {"listed", "trailing"})

    def test_packages(self):
        skills = list(app.ROOT.glob("*/skills/*/SKILL.md"))
        self.assertTrue(skills)
        with TemporaryDirectory() as folder:
            for skill in skills:
                path = Path(folder) / (skill.parent.name + ".zip")
                with self.assertRaises(ValueError):
                    app.export(skill, path, {"prompt": "run code"})
                app.export(skill, path, {app.QUESTIONS[5][0]: "Summarize decisions"})
                with ZipFile(path) as archive:
                    self.assertEqual(len(archive.namelist()), 2)
                    text = archive.read(skill.parent.name + "/SKILL.md").decode()
                    self.assertIn("Summarize decisions", text)
                    self.assertIn("reset setup", text)
                    self.assertIn("GUI clicks or taps from CLI commands", text)
                with self.assertRaises(FileExistsError):
                    app.export(skill, path, {})


if __name__ == "__main__":
    unittest.main()
