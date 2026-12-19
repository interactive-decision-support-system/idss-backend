import os
import unittest
from revision_dev import price_flags, load_dev, adapt
from run_multiturn_geval import check_constraint_drift_all_turns as check


class Development(unittest.TestCase):
    def test_boundaries(self):
        for price,expected in [(100,(False,False)),(101,(True,False)),
                               (105,(True,False)),(105.01,(True,True)),(None,None)]:
            self.assertEqual(price_flags(price,100),expected)

    def test_reserved_rejected(self):
        with self.assertRaises(ValueError):
            adapt(dict(split='heldout',id='H1'))

    @unittest.skipUnless(os.getenv('DEV_CSV'),'Requires private development fixture')
    def test_real_scenarios(self):
        a,b,c,d=sorted(load_dev(os.environ['DEV_CSV']),key=lambda x:x['id'])
        def last(sc,brand,price):
            return check(sc,[{}, {}, {'products':[dict(brand=brand,price=price)]}])['n_violations']
        self.assertEqual(last(a,'Test',945),0)
        self.assertEqual(last(a,'Test',946),1)
        self.assertEqual(last(b,'Test',950),0)
        self.assertEqual(last(c,'HP',850),0)
        self.assertEqual(last(c,'Dell',850),1)
        self.assertEqual(last(d,'Acer',900),0)
        self.assertEqual(last(d,'Acer',1100),1)
        self.assertIsNone(check(d,[{}, {}, {}])['drift_rate'])
