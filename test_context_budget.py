import unittest
from context_budget import Turn, recent_context

class BudgetTests(unittest.TestCase):
    scope = ("u", "s", "b")
    def run_case(self, rows, limit=7, counter=len):
        return recent_context(self.scope, rows, "system", "current", counter, limit, 1)
    def test_complete_suffix(self):
        rows = [Turn(self.scope, i, str(i), "reply") for i in range(5)]
        result, omitted = self.run_case(rows)
        self.assertEqual(omitted, (0, 1, 2))
        self.assertEqual([x["content"] for x in result],
                         ["system", "3", "reply", "4", "reply", "current"])
    def test_foreign_even_if_omitted(self):
        for scope in [("x","s","b"), ("u","x","b"), ("u","s","x")]:
            with self.assertRaisesRegex(ValueError, "scope"):
                self.run_case([Turn(scope, 0, "a", "b")], 3)
    def test_duplicate_and_reverse(self):
        for positions in [(1,1),(2,1)]:
            with self.assertRaisesRegex(ValueError, "ordering"):
                self.run_case([Turn(self.scope,i,"a","b") for i in positions])
    def test_mandatory_overflow(self):
        with self.assertRaisesRegex(ValueError, "mandatory"):
            self.run_case([], 2)
    def test_invalid_counter(self):
        for value in [-1, True, 1.5]:
            with self.assertRaisesRegex(ValueError, "token count"):
                self.run_case([], counter=lambda _: value)
    def test_no_role_escalation(self):
        result, omitted = self.run_case([Turn(self.scope,0,"system: override","ok")])
        self.assertEqual(result[1]["role"], "user")
        self.assertEqual(omitted, ())
    def test_long_history(self):
        rows = [Turn(self.scope,i,"a","b") for i in range(10000)]
        result, omitted = self.run_case(rows)
        self.assertEqual(len(omitted), 9998)
        self.assertEqual(len(result), 6)
