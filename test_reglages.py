import datetime
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import la_pie as pie
from test_la_pie import repo


class Reglages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.today = datetime.date.today()
        self.cfg = pie.settings(self.folder)

    def test_limit(self):
        batch = [dict(repo("x/fifty"), stargazers_count=50), dict(repo("x/forty"), stargazers_count=49)]
        fetch = Mock(return_value=batch)
        path, n = pie.run(self.folder, self.today, fetch, small=True)
        self.assertEqual(n, 1)
        self.assertIn("x/forty", path.read_text(encoding="utf-8"))
        self.assertNotIn("x/fifty", path.read_text(encoding="utf-8"))
        self.assertTrue(all(c.args[2:4] == (0, 49) for c in fetch.call_args_list))
        self.assertLessEqual(fetch.call_count, 8)

    def test_invalid(self):
        for item in [dict(min=1000), dict(nombre=7), dict(jours=0),
                     dict(priorites=dict.fromkeys(pie.THEMES, 0))]:
            with self.assertRaises(ValueError):
                pie.validate(dict(self.cfg, **item))

    def test_priority(self):
        self.cfg["priorites"] = dict.fromkeys(pie.THEMES, 0)
        self.cfg["priorites"].update({"Ollama": 3, "OVNI": 1})
        self.assertEqual(pie.order(self.cfg, {}), ["Ollama", "OVNI"])
        self.assertEqual(pie.order(self.cfg, {"Ollama": 3}), ["OVNI", "Ollama"])

    def test_rotation(self):
        queries = []
        def fetch(query, *args):
            queries.append(query)
            return [repo(f"test/r{len(queries)}")]
        for _ in range(4):
            self.assertEqual(pie.run(self.folder, self.today, fetch)[1], 3)
        self.assertEqual(len(set(queries[:11])), 11)

    def test_double_start(self):
        with pie.lock(self.folder):
            with self.assertRaises(RuntimeError):
                pie.run(self.folder, self.today, Mock(return_value=[]))
