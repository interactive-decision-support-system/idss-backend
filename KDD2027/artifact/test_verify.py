import unittest
from verify import read, summarize


class PilotIndependentChecks(unittest.TestCase):
    def test_counts(self):
        c,s=read()
        d=summarize(c,s)
        self.assertEqual(d["idss_nosession"]["all"],[10,55])
        self.assertEqual(d["idss_nosession"]["omit"]["1"],[0,45])
        self.assertEqual(d["idss"]["omit"]["1"],[0,45])
        self.assertEqual([round(x,3) for x in d["percent"]],[1.488,96.932,1.580])

    def test_corrupt(self):
        c,s=read()
        for bad in [(c[:-1],s),(c,s+[s[0]]),([dict(c[0],checks="-1")]+c[1:],s)]:
            with self.assertRaises(ValueError):
                summarize(*bad)


if __name__=="__main__":
    unittest.main()
