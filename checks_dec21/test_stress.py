import unittest
import stress as s


class Fixtures(unittest.TestCase):
    def test_replay(self):
        expected = s.json.loads(s.Path(__file__).with_name("results.json").read_text())
        for name, fn in [("historical", s.c.historical), ("revised", s.c.assess)]:
            self.assertEqual(s.trial(fn), expected[name])

    def test_boundary(self):
        data = s.trial(s.c.assess)
        self.assertEqual(
            [v for t, _, _, v in data["rows"] if t == "allowed"],
            ["pass", "fail", "fail", "unknown"],
        )
        self.assertEqual(data["counts"]["fail->pass"], 0)
        self.assertEqual(
            data["trace"][:3], [{"exclude": "fail"}, {}, {"presence": "pass"}]
        )
        self.assertEqual([x["budget"] for x in data["trace"][3:]], ["fail", "pass"])
