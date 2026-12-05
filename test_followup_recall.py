import unittest
from bounded_recall import bounded_recall
from context_budget import Turn

class FollowupTests(unittest.TestCase):
    scope=('u','s','b')
    def select(self, correction='Нет, лучше 9002.', enabled=True, limit=9):
        rows=[Turn(self.scope,i,q,'Принято.') for i,q in enumerate([
            'Порт Маяк 9001.',correction,'Погода','Датчик','Калибровка'])]
        return bounded_recall(self.scope,rows,'sys','Порт Маяк?',len,limit,1,recent=1,followups=enabled)
    def test_baseline_misses_correction(self):
        self.assertEqual(self.select(enabled=False)[1],(0,4))
    def test_preserve_adjacent_correction(self):
        self.assertEqual(self.select()[1],(0,1,4))
    def test_english(self):
        self.assertEqual(self.select('Actually, 9002.')[1],(0,1,4))
    def test_unrelated_successor(self):
        self.assertEqual(self.select('Погода солнечная.')[1],(0,4))
    def test_atomic_budget(self):
        self.assertEqual(self.select(limit=7)[1],(4,))
    def test_invalid_flag(self):
        with self.assertRaises(ValueError):
            self.select(enabled=1)
