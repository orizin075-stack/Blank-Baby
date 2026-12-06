import unittest
from rules import fit,SchoolError
class RuleTest(unittest.TestCase):
 def setUp(self):
  self.a={'source':'teacher','points':[[0,1],[6,4],[20,11]]};self.b={'source':'check','points':[[2,2],[12,7]]}
 def test_exact_fraction(self):
  self.assertEqual(fit(self.a,self.b)['slope'],'1/2')
 def test_conflict(self):
  self.b['points'][1][1]=9
  with self.assertRaises(SchoolError):fit(self.a,self.b)
 def test_overlap(self):
  self.b['points'][0]=[6,4]
  with self.assertRaises(SchoolError):fit(self.a,self.b)
 def test_same_label(self):
  self.b['source']='teacher'
  with self.assertRaises(SchoolError):fit(self.a,self.b)
 def test_out_of_range(self):
  self.b['points'][0]=[24,13]
  with self.assertRaises(SchoolError):fit(self.a,self.b)
 def test_bool(self):
  self.b['points'][0][0]=True
  with self.assertRaises(SchoolError):fit(self.a,self.b)
