import unittest
from matched_shop import mutate, grade


class Study(unittest.TestCase):
    def test_states(self):
        a = {"maximum_usd": 1200}
        b = {"maximum_usd": 900, "avoid": "HP"}
        self.assertEqual(mutate(a, b, "stale"), a)
        self.assertEqual(mutate(a, b, "drop"), {"avoid": "HP"})
        self.assertEqual(mutate(a, b, "insert")["maximum_usd"], 300)
        self.assertEqual(mutate(a, b, "reset"), {})
        self.assertEqual(mutate(a, b, "sham"), b)
        self.assertEqual(b["maximum_usd"], 900)

    def test_products(self):
        r = dict(brand_after="Acer", budget_after="1000")
        self.assertEqual(grade(r, [], 2), "empty")
        self.assertTrue(grade(r, [["ACER", "x", 800]], 2)["brand"])
        d = grade(r, [["HP", "x", 1040]], 2)
        self.assertTrue(d["price"])
        self.assertFalse(d["tolerance"])

    def test_no_calls(self):
        from guarded import paid, A
        from unittest.mock import patch

        with patch.dict("os.environ", {"ALLOW_BILLED_RUN": "no"}):
            with self.assertRaises(RuntimeError):
                paid(A, [])


class Recorded(unittest.TestCase):
    def test_totals(self):
        import json
        from pathlib import Path

        data = json.loads(Path(__file__).with_name("shop_summary.json").read_text())
        for m, arms in data["shopping"].items():
            for a in arms.values():
                self.assertEqual(a["covered"] + a.get("empty", 0), 8)
                self.assertLessEqual(a["violations"], a["covered"])
            self.assertEqual(arms["sham"]["state_changed"], 0)
            t = data["retail"][m]
            self.assertEqual(t["scored"] + t.get("ValueError", 0), 40)
