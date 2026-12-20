import unittest
from exchange import state
from collections import Counter


class Exchange(unittest.TestCase):
    def test_partial(self):
        for n in range(1, 6):
            items = list(range(n))
            pairs = [(i, i + n) for i in items]
            full = state(items, pairs)
            self.assertEqual(full, Counter(range(n, 2 * n)))
            for i in items:
                self.assertNotEqual(full, state(items, pairs[:i] + pairs[i + 1 :]))

    def test_repeated(self):
        self.assertEqual(state(["a", "a"], [("a", "b")]), Counter("ab"))

    def test_missing(self):
        with self.assertRaises(ValueError):
            state(["b"], [("a", "c")])
