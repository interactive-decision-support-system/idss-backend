import unittest

import audit as a


class Audit(unittest.TestCase):
    def test_no_evidence(self):
        self.assertIsNone(a.metrics(0, 0, 1, 0)["precision"])
        self.assertEqual(
            a.verdict(8, 3, dict(products=[], assistant="HP")), "no_products"
        )
        self.assertEqual(a.verdict(8, 3, dict(products=[{}])), "unknown")

    def test_counts(self):
        self.assertEqual(a.metrics(2, 2, 0, 1)["f1"], 2 / 3)
        self.assertEqual(
            a.coverage(["pass", "unknown", "fail", "no_products", "inactive"])[
                "coverage"
            ],
            0.5,
        )

    def test_design(self):
        r = a.run()
        for row in r["mutations"].values():
            self.assertEqual(row["tp"] + row["fn"], 30)
            self.assertEqual(row["tn"] + row["fp"], 20)
        self.assertEqual(r["by_kind"]["R_stale_negated"]["fail"], 5)
        self.assertEqual(
            r["carryover"],
            dict(
                v2_detected=55, turn_level_detected=55, s_constraint_detected=40, n=55
            ),
        )
        self.assertEqual(r["by_kind"]["R_allowed"]["inactive"], 5)
        self.assertEqual({v["active"] for v in r["turns"].values()}, {115})
