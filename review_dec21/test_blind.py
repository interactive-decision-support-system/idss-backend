import csv,json,tempfile,unittest
from pathlib import Path
from blind import records,write
class Forms(unittest.TestCase):
    def test_split(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"forms"
            write(target,records())
            key=json.loads((target/"PRIVATE_lookup.json").read_text())
            for r in [1,2]:
                with (target/f"reviewer{r}.csv").open() as file:
                    rows=list(csv.reader(file))[1:]
                self.assertEqual(len(rows),460)
                self.assertEqual(len(set(tuple(key[row[0]]) for row in rows)),460)
                self.assertTrue(all(row[2:]==["","",""] for row in rows))
    def test_empty(self):
        with self.assertRaises(ValueError):write(None,[])
