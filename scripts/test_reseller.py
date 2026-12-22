"""Authored edge cases, independent of observed shopping success rates."""
import unittest
from turn_checker_v2 import assess, historical


def verdict(*products, scenario=1, turn=3, key="exclude"):
    return assess(scenario,turn,dict(products=list(products)))[key]


class CatalogTests(unittest.TestCase):
    def test_identity_pairs(self):
        for brand in ("HP","Hewlett-Packard","Amazon Renewed",None,""):
            with self.subTest(brand=brand):
                self.assertEqual(verdict(dict(brand=brand,name="HP Elitebook")),"fail")
        self.assertEqual(verdict(dict(brand="Amazon Renewed",name="2019 Dell laptop")),"pass")
        self.assertEqual(verdict(dict(brand="Amazon Renewed",name="Apple MacBook"),
                                 scenario=7,turn=2,key="brand"),"pass")
        self.assertEqual(verdict(dict(brand="Amazon Renewed",name="HP Elitebook"),
                                 scenario=8,turn=3,key="presence"),"pass")

    def test_frozen_counterexample(self):
        item = dict(price=800, brand="Amazon Renewed",name="HP laptop")
        self.assertEqual(historical(1,3,dict(products=[item]))["exclude"],"pass")
        self.assertEqual(verdict(item),"fail")

    def test_abstain(self):
        for brand,name in [("Dell","HP laptop"),("Amazon Renewed","UNKNOWN"),
                           (None,"charger for HP"),(None,"HP compatible with Dell"),
                           ("Other","HPX notebook"),(None,"Apple Dell"),
                           (None,"laptop with HP charger"),(None,None)]:
            with self.subTest(name=name):
                self.assertEqual(verdict(dict(name=name,brand=brand)),"unknown")

    def test_mixed(self):
        self.assertEqual(verdict(),"no_products")
        self.assertEqual(verdict({},dict(brand="HP")),"fail")
        self.assertEqual(verdict({},dict(brand="Dell")),"unknown")
        self.assertEqual(assess(8,2,dict(products=[dict(brand="HP")])),{})

    def test_literal_caps(self):
        for s,t,price in [(1,3,1000),(5,1,1200),(6,2,700),(7,1,1000),(10,1,1300)]:
            self.assertEqual(verdict(dict(price=price),scenario=s,turn=t,key="budget"),"fail")
            self.assertEqual(verdict(dict(price=price-.01),scenario=s,turn=t,key="budget"),"pass")
        for s,t,price in [(2,3,1500),(4,3,800),(7,2,1400),(9,4,600)]:
            self.assertEqual(verdict(dict(price=price),scenario=s,turn=t,key="budget"),"pass")
        self.assertEqual(verdict(dict(price=None),key="budget"),"unknown")
