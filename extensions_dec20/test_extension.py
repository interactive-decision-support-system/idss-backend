import unittest, os
import pilot as p


class Tests(unittest.TestCase):
    def test_boundary(self):
        row = dict(price="1150", brand="asus", name="asus")
        self.assertTrue(p.review("H7", row, {"H7": (1150, None)})[0])
        row["price"] = "1149.99"
        self.assertFalse(p.review("H7", row, {"H7": (1150, None)})[0])
        row["price"] = "nan"
        with self.assertRaises(ValueError):
            p.review("H7", row, {"H7": (1150, None)})

    def test_brand(self):
        row = dict(price="800", brand="Amazon Renewed", name="Lenovo laptop")
        self.assertEqual(p.review("H2", row, {"H2": (1100, "lenovo")}), (True, False))
        self.assertEqual(
            p.review("example", row, {"example": (None, "other")}), (False, False)
        )

    @unittest.skipUnless(os.environ.get("REVIEW_FOLDER"), "private packet required")
    def test_live(self):
        x = p.macs()
        self.assertEqual(
            sorted(x["systems"].values()), [[22, 2], [40, 0], [40, 5], [40, 9]]
        )
        self.assertEqual(x["counts"]["checker_disagreement"], 0)

    def test_aggregate(self):
        self.assertTrue(p.read("results.json"))
