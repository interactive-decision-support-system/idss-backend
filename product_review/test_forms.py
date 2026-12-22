import csv, json, tempfile, unittest
from pathlib import Path
from forms import *


class TestPackets(unittest.TestCase):
    def test_review(self):
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t)
            with (folder / "test.csv").open("w") as f:
                w = csv.writer(f)
                w.writerow(["item", *FIELDS])
                for i in range(392):
                    w.writerow([str(i), str(i % 264), *["X"] * 5])
            root = folder / "packet"
            prepare(folder / "test.csv", root)
            forms = []
            for name in ["first", "second"]:
                rows = load(root / (name + ".csv"))
                self.assertEqual(len(rows), 264)
                with self.assertRaises(ValueError):
                    check(rows, rows)
                done = [dict(r, verdict="pass", reason="example") for r in rows]
                with self.assertRaises(ValueError):
                    check(rows, done[:-1])
                with self.assertRaises(ValueError):
                    check(rows, [dict(done[0], price="changed")] + done[1:])
                forms.append(folder / (name + ".csv"))
                with forms[-1].open("w") as f:
                    w = csv.DictWriter(f, fieldnames=HEADER)
                    w.writeheader()
                    w.writerows(done)
            self.assertEqual(compare(root, *forms), {"pass / pass": 264})
            with self.assertRaises(ValueError):
                compare(root, *reversed(forms))
