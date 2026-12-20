import datetime
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import la_pie as pie
import sens
from test_la_pie import repo


class SensLocal(unittest.TestCase):
    def test_no_stars_in_vectors(self):
        items = [dict(repo("x/game"), stargazers_count=950),
                 dict(repo("x/files"), stargazers_count=0)]

        def encode(texts):
            self.assertNotIn("950", str(texts))
            return [[1, 0], [0, 1], [1, 0]]

        self.assertEqual(sens.best(items, "retrouver un fichier", encode), items[1])

    def test_readme_and_private_goal(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            conf = dict(pie.DEFAULT, tri="sens", nombre=1, besoin="objectif privé")
            pie.save(folder / "reglages.json", json.dumps(conf))
            def fetch(q, since, low, high, sort):
                self.assertNotIn("privé", q)
                if "in:readme" in q:
                    return [dict(repo("x/new"), stargazers_count=0)]
                return []
            with patch("sens.best", side_effect=lambda pool, goal: pool[0]):
                path, count = pie.run(folder, datetime.date.today(), fetch)
                self.assertEqual(count, 1)
                self.assertIn("x/new", path.read_text(encoding="utf-8"))

    def test_all_topics(self):
        self.assertEqual(set(sens.GOALS), set(pie.THEMES))
