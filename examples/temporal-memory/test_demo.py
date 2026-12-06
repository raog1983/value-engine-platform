import unittest

from demo import open_demo, resolve

class TemporalMemoryTests(unittest.TestCase):
    def setUp(self):
        self.db = open_demo()
        self.addCleanup(self.db.close)

    def test_no_lookahead(self):
        result = resolve(self.db, "2030-03-25", "2030-03-26")
        self.assertEqual(result["review_days"], 5)
        self.assertEqual(result["evidence"][0]["source"], "demo-pilot-v1")

    def test_retroactive_correction(self):
        result = resolve(self.db, "2030-03-25", "2030-04-10")
        self.assertEqual(result["review_days"], 10)
        self.assertEqual(result["evidence"][0]["source"], "demo-policy-v1")

    def test_correction_boundary(self):
        self.assertEqual(resolve(self.db, "2030-03-20", "2030-04-11")["review_days"], 5)
        self.assertEqual(resolve(self.db, "2030-03-21", "2030-04-11")["review_days"], 10)

    def test_no_rule(self):
        self.assertEqual(resolve(self.db, "2029-12-31", "2030-04-11"),
                         {"status": "no_rule", "review_days": None, "evidence": []})

    def test_conflict(self):
        self.db.execute("INSERT INTO rule_revision VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        ("other", 1, 20, "2030-03-01", "2030-04-01", "2030-03-01", 7, "demo-other"))
        result = resolve(self.db, "2030-03-25", "2030-03-26")
        self.assertEqual(result["status"], "conflict")
        self.assertIsNone(result["review_days"])
        self.assertEqual({v["source"] for v in result["evidence"]}, {"demo-other", "demo-pilot-v1"})

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            resolve(self.db, "2030-02-30", "2030-04-11")

if __name__ == "__main__":
    unittest.main()
