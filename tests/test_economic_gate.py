"""Offline arithmetic checks only; no provider calls or routing implementation."""
import unittest
from fractions import Fraction as F

class EconomicGateTests(unittest.TestCase):
    def test_cost_per_success_includes_failures(self):
        self.assertEqual(F(100, 1) / 80, F(5, 4))

    def test_cascade_break_even(self):
        p, c, q = F(3,4), F(1,10), F(3,5)
        threshold = c*q/p
        def cpa(d):
            return (c+(1-p)*d)/(p+(1-p)*q)
        self.assertEqual(cpa(threshold), c/p)
        self.assertLess(cpa(threshold/2), c/p)
        self.assertGreater(cpa(threshold*2), c/p)

    def test_resolution_floor_changes_selection(self):
        rows = [('cheap', F(74,100), F(5,100)), ('strong', F(82,100), F(9,100))]
        def select(floor):
            return min((r for r in rows if r[1]>=floor), key=lambda r:r[2]/r[1])[0]
        self.assertEqual(select(F(74,100)), 'cheap')
        self.assertEqual(select(F(80,100)), 'strong')

if __name__ == '__main__':
    unittest.main()
