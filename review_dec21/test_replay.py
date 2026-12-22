import json
import unittest
from pathlib import Path
from replay import compare, state


class Replay(unittest.TestCase):
    def test_frozen(self):
        rows = compare()
        self.assertEqual(rows,json.loads(Path(__file__).with_name("results.json").read_text()))
        for name, expected in {"idss":6,"no_session":3,"gpt":0,"gemini":0}.items():
            row = rows[name]
            self.assertEqual(row['original'], row['price'])
            self.assertEqual(row['name'], row['both'])
            self.assertEqual(row['transitions'].get('pass->unknown',0),expected)
            self.assertEqual(sum(row['both'].values()),115)

    def test_state(self):
        self.assertEqual(state(dict(budget='unknown',exclude='fail')),'fail')
        self.assertEqual(state(dict(budget='fail',budget_105='pass')),'fail')
        self.assertEqual(state({}),'inactive')
