import unittest
from engine import *
class Tests(unittest.TestCase):
    def test_vertex(self): self.assertEqual(conflicts([[(0,0),(1,0)],[(2,0),(1,0)]])[0][-1],'sommet')
    def test_edge(self): self.assertEqual(conflicts([[(0,0),(1,0)],[(1,0),(0,0)]])[0][-1],'arete')
    def test_hold(self): self.assertTrue(conflicts([[(0,0)],[(2,0),(1,0),(0,0)]]))
    def test_swap(self):
        s=Scenario(3,2,frozenset(),((0,0),(2,0)),((2,0),(0,0)))
        self.assertFalse(solve(s,'independent').success); self.assertTrue(valid(s,solve(s,'multi').paths))
    def test_impossible(self):
        s=Scenario(2,1,frozenset(),((0,0),(1,0)),((1,0),(0,0)))
        r=solve(s,horizon=8); self.assertFalse(r.success); self.assertEqual(r.paths,[])
    def test_presets(self):
        for i in range(3):
            s=preset(i); r=solve(s); self.assertTrue(r.success); self.assertTrue(valid(s,r.paths))
    def test_reservations(self):
        r=Reservations(); r.add([(0,0),(1,0)]); self.assertTrue(r.blocked((1,0),(0,0),0)); self.assertTrue(r.blocked((2,0),(1,0),8))
    def test_unreachable(self):
        s=Scenario(3,1,frozenset({(1,0)}),((0,0),),((2,0),)); self.assertFalse(solve(s).success)
    def test_start_goal(self):
        s=Scenario(2,2,frozenset(),((0,0),),((0,0),)); self.assertEqual(solve(s).makespan,0)
if __name__=='__main__': unittest.main()
