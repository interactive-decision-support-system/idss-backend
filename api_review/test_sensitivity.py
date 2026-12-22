import unittest, json
from pathlib import Path
from sensitivity import summarize


class Metrics(unittest.TestCase):
    def test_agreement(self):
        rows = json.loads(Path(__file__).with_name("outcomes.json").read_text())
        self.assertEqual(summarize(rows)["positive"], 32)
        self.assertEqual(summarize(rows)["bounds"], [80.102, 86.99])
        self.assertEqual(summarize({"x": [1, 1, 0, 1, 1, 0]})["positive"], 50)

    def test_abstain(self):
        stats = summarize({"x": [0, 0, 1, 0, 0, 3]})
        self.assertIsNone(stats["positive"])
        self.assertEqual(stats["bounds"], [0, 100])
        with self.assertRaises(ValueError):
            summarize({"x": [-1] * 6})
