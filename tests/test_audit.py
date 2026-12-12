import unittest
from engine import *
from audit import exact, reachable
class AuditTests(unittest.TestCase):
    def test_exact_swap(self):
        s=Scenario(2,2,frozenset(),((0,0),(1,0)),((1,0),(0,0)))
        self.assertEqual(exact(s),3)
    def test_exact_impossible(self):
        s=Scenario(2,1,frozenset(),((0,0),(1,0)),((1,0),(0,0)))
        self.assertIsNone(exact(s))
    def test_disconnected(self):
        s=Scenario(3,1,frozenset({(1,0)}),((0,0),),((2,0),))
        self.assertFalse(reachable(s,s.starts[0],s.goals[0]))
    def test_all_presets_modes(self):
        for k in range(3):
            for m in ('independent','fixed','far','near','multi'):
                s=preset(k);r=solve(s,m)
                if r.success:self.assertTrue(valid(s,r.paths))
    def test_invalid_jump(self):
        s=Scenario(3,1,frozenset(),((0,0),),((2,0),))
        self.assertFalse(valid(s,[[(0,0),(2,0)]]))
