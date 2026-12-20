import unittest
from turn_checker_v2 import assess, replay

def check(s,t,*products):
    return assess(s,t,dict(products=products,assistant="No HP laptops are available"))

class TestChecker(unittest.TestCase):
    def test_reversal(self):
        hp = dict(brand='HP')
        self.assertEqual(check(8,1,hp)['exclude'],'fail')
        self.assertEqual(check(8,2,hp),{})
        self.assertEqual(check(8,3)['presence'],'no_products')
        self.assertEqual(check(8,3,{})['presence'],'unknown')
        self.assertEqual(check(8,3,{},hp)['presence'],'pass')

    def test_overwrite(self):
        item = dict(price=1200,brand='Dell')
        self.assertEqual(check(7,1,item)['budget'],'fail')
        self.assertEqual(check(7,2,item)['budget'],'pass')
        self.assertEqual(check(7,3,item)['brand'],'fail')
        self.assertEqual(check(7,3,dict(price=1410))['budget_105'],'pass')
        self.assertEqual(check(7,3,dict(price=1410))['budget'],'fail')

    def test_types(self):
        self.assertEqual(check(9,3,{},dict(name='HP Chromebook'))['no_chromebook'],'fail')
        self.assertEqual(check(9,4,dict(os='Chrome OS'))['os'],'fail')
        self.assertEqual(check(9,5,dict(os='Windows 11'))['os'],'pass')
        self.assertEqual(check(9,4,dict(name='HP'))['os'],'unknown')

    def test_missing(self):
        for value in (None,0,False,float('nan'),'1200'):
            self.assertEqual(check(1,4,dict(price=value))['budget'],'unknown')
        self.assertEqual(check(10,1,dict(weight_lb=4))['weight_lb'],'fail')
        self.assertEqual(check(3,2,dict(dedicated_gpu=False))['dedicated_gpu'],'fail')
        self.assertEqual(check(1,4,dict(ram_gb=8))['ram_gb'],'fail')

    def test_release(self):
        r = replay()
        self.assertEqual(r['no_session']['no_chromebook']['fail'],6)
        self.assertEqual(r['no_session']['brand']['fail'],10)
        self.assertEqual(sum(r[k]['presence']['no_products'] for k in ('gpt','gemini')),9)
        for counts in r.values():
            self.assertEqual(sum(counts['budget'].values()),85)
            self.assertEqual(sum(counts['os'].values()),15)
