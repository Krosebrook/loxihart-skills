import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from patch_tonone import apply, diff_trees


SETUP = {"event": "post_install", "command": "bash scripts/setup.sh", "description": "Setup"}
ATLAS = {"event": "PostToolUse", "tool": "Agent", "description": "Changelog",
         "prompt": "Record a changelog entry"}


class LegacyTeamHooksTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vendor = Path(tmp.name)
        manifest = self.vendor / ".claude-plugin" / "marketplace.json"
        manifest.parent.mkdir()
        manifest.write_text('{"plugins": []}\n', encoding="utf-8")

    def write_hook(self, plugin: str, data: dict[str, object]) -> Path:
        path = self.vendor / plugin / "hooks" / "hooks.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(data, ensure_ascii=False) + "\r\n").encode("utf-8"))
        return path

    def test_check_is_read_only_then_apply_preserves_bytes_and_is_idempotent(self) -> None:
        paths = [self.write_hook("team/apex", {"hooks": [SETUP]}),
                 self.write_hook("team/atlas", {"hooks": [SETUP, ATLAS]})]
        original = [path.read_bytes() for path in paths]
        self.assertEqual(apply(self.vendor, check=True), 1)
        for path, expected in zip(paths, original, strict=True):
            self.assertEqual(path.read_bytes(), expected)
            self.assertFalse(path.with_name("post-install.upstream.json").exists())
        self.assertEqual(apply(self.vendor), 0)
        self.assertEqual(apply(self.vendor, check=True), 0)
        self.assertEqual(apply(self.vendor), 0)
        for path, expected in zip(paths, original, strict=True):
            self.assertFalse(path.exists())
            self.assertEqual(path.with_name("post-install.upstream.json").read_bytes(), expected)

    def test_other_configs_are_not_archived(self) -> None:
        fixtures = [
            ("team/a", {"hooks": {"PreToolUse": []}}),
            ("team/b", {"hooks": [SETUP], "PreToolUse": []}),
            ("team/c", {"hooks": [SETUP, {"event": "PermissionRequest"}]}),
            ("team/d", {"hooks": [SETUP, ATLAS]}),
            ("team/e", {"hooks": [dict(SETUP, permissions={})]}),
            ("team/f", {"hooks": [dict(SETUP, command="unexpected")]}),
            ("bundle/engineering", {"hooks": [SETUP]}),
            ("templates/new-agent", {"hooks": {"Setup": []}}),
        ]
        files = [self.write_hook(plugin, data) for plugin, data in fixtures]
        before = [path.read_bytes() for path in files]
        self.assertEqual(apply(self.vendor), 0)
        self.assertEqual([path.read_bytes() for path in files], before)
        self.assertEqual(list(self.vendor.rglob("post-install.upstream.json")), [])

    def test_conflict_fails_before_any_move(self) -> None:
        first = self.write_hook("team/apex", {"hooks": [SETUP]})
        second = self.write_hook("team/atlas", {"hooks": [SETUP, ATLAS]})
        dest = second.with_name("post-install.upstream.json")
        dest.write_bytes(b"different")
        with self.assertRaisesRegex(SystemExit, "conflicting upstream hook metadata"):
            apply(self.vendor)
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())
        self.assertEqual(dest.read_bytes(), b"different")

    def test_identical_destination_is_preserved(self) -> None:
        src = self.write_hook("team/apex", {"hooks": [SETUP]})
        original = src.read_bytes()
        dest = src.with_name("post-install.upstream.json")
        dest.write_bytes(original)
        self.assertEqual(apply(self.vendor), 0)
        self.assertFalse(src.exists())
        self.assertEqual(dest.read_bytes(), original)

    def test_duplicate_json_key_is_rejected(self) -> None:
        src = self.write_hook("team/apex", {"hooks": [SETUP]})
        original = b'{"hooks": {}, "hooks": ' + json.dumps([SETUP]).encode() + b'}'
        src.write_bytes(original)
        with self.assertRaisesRegex(SystemExit, "duplicate JSON key"):
            apply(self.vendor)
        self.assertEqual(src.read_bytes(), original)
        self.assertFalse(src.with_name("post-install.upstream.json").exists())


class PrebuiltHookBinariesTest(unittest.TestCase):
    """Patch 7: prebuilt hook programs are dropped so launch.sh runs the JS hooks."""

    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vendor = Path(tmp.name)
        manifest = self.vendor / ".claude-plugin" / "marketplace.json"
        manifest.parent.mkdir()
        manifest.write_text('{"plugins": []}\n', encoding="utf-8")
        self.bin = self.vendor / "bin"
        self.bin.mkdir()
        for name in ("tonone-hook-linux-x64", "tonone-hook-darwin-arm64", "SHA256SUMS", "STAMP"):
            (self.bin / name).write_bytes(b"x")
        self.installer = self.vendor / "scripts" / "install-rust-bins.sh"
        self.installer.parent.mkdir()
        self.installer.write_text("#!/bin/sh\n", encoding="utf-8")
        (self.vendor / "scripts" / "bench-hooks.sh").write_text("#!/bin/sh\n", encoding="utf-8")

    def test_check_reports_then_apply_drops_bins_and_is_idempotent(self) -> None:
        self.assertEqual(apply(self.vendor, check=True), 1)
        self.assertEqual(len(list(self.bin.iterdir())), 4)
        self.assertEqual(apply(self.vendor), 0)
        self.assertFalse(self.bin.exists())
        self.assertFalse(self.installer.exists())
        self.assertEqual(apply(self.vendor, check=True), 0)

    def test_installer_is_dropped_even_without_bins(self) -> None:
        for path in self.bin.iterdir():
            path.unlink()
        self.bin.rmdir()
        self.assertEqual(apply(self.vendor, check=True), 1)
        self.assertEqual(apply(self.vendor), 0)
        self.assertFalse(self.installer.exists())
        self.assertTrue((self.vendor / "scripts" / "bench-hooks.sh").exists())

    def test_symlinked_installer_is_refused(self) -> None:
        self.installer.unlink()
        self.installer.symlink_to(self.vendor / "scripts" / "bench-hooks.sh")
        with self.assertRaises(SystemExit):
            apply(self.vendor)
        self.assertTrue((self.vendor / "scripts" / "bench-hooks.sh").exists())

    def test_other_files_in_bin_are_kept(self) -> None:
        (self.bin / "README.md").write_text("keep\n", encoding="utf-8")
        self.assertEqual(apply(self.vendor), 0)
        self.assertEqual([p.name for p in self.bin.iterdir()], ["README.md"])

    def test_symlinked_binary_is_refused(self) -> None:
        (self.bin / "tonone-hook-linux-x64").unlink()
        (self.bin / "tonone-hook-linux-x64").symlink_to(self.bin / "STAMP")
        with self.assertRaises(SystemExit):
            apply(self.vendor)
        self.assertTrue((self.bin / "STAMP").exists())


class DiffTreesTest(unittest.TestCase):
    """verify relies on diff_trees to catch hand edits under vendor/tonone."""

    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.expected = Path(tmp.name) / "expected"
        self.actual = Path(tmp.name) / "actual"
        for root in (self.expected, self.actual):
            (root / "skills" / "a").mkdir(parents=True)
            (root / "skills" / "a" / "SKILL.md").write_text("same\n", encoding="utf-8")

    def test_identical_trees_have_no_drift(self) -> None:
        self.assertEqual(diff_trees(self.expected, self.actual),
                         {"missing": [], "extra": [], "changed": []})

    def test_reports_changed_extra_and_missing(self) -> None:
        (self.actual / "skills" / "a" / "SKILL.md").write_text("edited\n", encoding="utf-8")
        (self.actual / "stray.txt").write_text("x", encoding="utf-8")
        (self.expected / "gone.md").write_text("x", encoding="utf-8")
        self.assertEqual(diff_trees(self.expected, self.actual), {
            "missing": ["gone.md"], "extra": ["stray.txt"], "changed": ["skills/a/SKILL.md"]})

    def test_source_json_and_git_dir_are_ignored(self) -> None:
        (self.actual / ".source.json").write_text('{"last_sync": "now"}', encoding="utf-8")
        (self.actual / ".git").mkdir()
        (self.actual / ".git" / "HEAD").write_text("ref", encoding="utf-8")
        self.assertEqual(diff_trees(self.expected, self.actual),
                         {"missing": [], "extra": [], "changed": []})

