import unittest
from context_budget import Turn
from history_recall import recall_context

class RecallTests(unittest.TestCase):
    scope = ("u","s","b")
    def rows(self):
        return [Turn(self.scope, i, q, a) for i,(q,a) in enumerate([
            ("Project Falcon", "old"), ("Project Falcon", "corrected"),
            ("weather", "sun"), ("unrelated", "ok")])]
    def call(self, rows, **kwargs):
        return recall_context(self.scope, rows, "system", "Falcon", len, 7, 1, **kwargs)
    def test_latest_relevant_and_recent(self):
        payload, recalled, omitted = self.call(self.rows())
        self.assertEqual(recalled, (1,))
        self.assertEqual(omitted, (0,2))
        self.assertEqual([m["content"] for m in payload],
                         ["system","Project Falcon","corrected","unrelated","ok","Falcon"])
    def test_no_recall(self):
        _, recalled, omitted = self.call(self.rows(), max_recalled=0)
        self.assertEqual(recalled, ())
        self.assertEqual(omitted, (0,1))
    def test_foreign_history(self):
        with self.assertRaisesRegex(ValueError,"scope"):
            self.call([Turn(("other","s","b"),0,"Falcon","secret")]+self.rows()[1:])
    def test_empty(self):
        payload, recalled, omitted = self.call([])
        self.assertEqual(len(payload),2)
        self.assertEqual((recalled,omitted),((),()))
    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            self.call(self.rows(),max_recalled=True)
    def test_original_roles(self):
        payload, _, _ = self.call(self.rows())
        self.assertEqual([m["role"] for m in payload],
                         ["system","user","assistant","user","assistant","user"])
