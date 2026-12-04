import unittest
from bounded_recall import bounded_recall
from context_budget import Turn
class BoundedTests(unittest.TestCase):
    scope=('u','s','b')
    def call(self,rows,**kw):
        return bounded_recall(self.scope,rows,'sys','Falcon',len,7,1,recent=1,**kw)
    def rows(self):
        return [Turn(self.scope,i,q,a) for i,(q,a) in enumerate(
            [('Falcon','old'),('Falcon','new'),('weather','sun'),('other','ok')])]
    def test_latest(self):
        _,ids,omitted,calls=self.call(self.rows())
        self.assertEqual((ids,omitted,calls),((1,3),(0,2),4))
    def test_page(self):
        with self.assertRaisesRegex(ValueError,'page'):
            self.call(iter(self.rows()),page_limit=2)
    def test_scope(self):
        with self.assertRaisesRegex(ValueError,'scope'):
            self.call([Turn(('x','s','b'),0,'a','b')]+self.rows()[1:])
    def test_chars(self):
        with self.assertRaisesRegex(ValueError,'character'):
            self.call(self.rows(),char_limit=10)
    def test_prompt_cap(self):
        with self.assertRaisesRegex(ValueError,'recent'):
            self.call(self.rows(),prompt_chars=8)
    def test_skip_large_full_prompt(self):
        _,ids,_,calls=self.call(self.rows(),prompt_chars=30)
        self.assertEqual(ids,(1,3))
        self.assertLessEqual(calls,3)
    def test_empty(self):
        _,ids,omitted,calls=self.call([])
        self.assertEqual((ids,omitted,calls),((),(),1))
