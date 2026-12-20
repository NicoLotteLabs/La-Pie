import datetime
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from la_pie import candidates, run


def repo(name, license_id="MIT"):
    return dict(full_name=name, fork=False, archived=False, license=dict(spdx_id=license_id),
                pushed_at="2026-01-01", stargazers_count=42)


class Tests(unittest.TestCase):
    def test_filters(self):
        item = repo("a/b")
        invalid = [repo("c/d", "GPL"), dict(item, license=None), dict(item, fork=True),
                   dict(item, archived=True), repo("A/seen"), repo("bad name")]
        self.assertEqual(list(candidates(invalid + [item], {"a/seen"})), [item])

    def test_history(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for _ in range(2):
                run(root, datetime.date.today(), lambda *_: [repo("a/b")])
            self.assertEqual(sum(f.read_text(encoding="utf-8").count("github.com/a/b")
                                 for f in root.glob("*.md")), 1)

    def test_interruption(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(OSError):
                run(root, datetime.date.today(), Mock(side_effect=[[repo("a/b")], OSError()]))
            self.assertFalse((root / "vus.json").exists())
