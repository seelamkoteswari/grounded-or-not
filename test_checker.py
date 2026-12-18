import unittest
from checker import check, EXAMPLES, POLICY


class GroundingTests(unittest.TestCase):
    def test_examples(self):
        expected = {
            "supported": ["supported", "supported"],
            "unsupported": ["unsupported"],
            "mixed": ["supported", "unsupported"],
            "contradiction": ["contradicted"],
            "unrelated": ["unsupported"],
        }
        for name, labels in expected.items():
            with self.subTest(case=name):
                rows = check(POLICY, EXAMPLES[name])
                self.assertEqual([row["verdict"] for row in rows], labels)

    def test_preserves_original_evidence(self):
        row = check(POLICY, "SHIPPING  is free!")[0]
        self.assertEqual(row["evidence"], ["Shipping is free."])

    def test_changed_deadline_and_dropped_condition(self):
        for answer in ("Returns are allowed within 30 days.", "Returns are allowed."):
            self.assertEqual(check(POLICY, answer)[0]["verdict"], "unsupported")

    def test_negative_policy(self):
        row = check("Shipping is not free.", "Shipping is free.")[0]
        self.assertEqual(row["verdict"], "contradicted")

    def test_conflict(self):
        row = check(POLICY + " Shipping is not free.", "Shipping is free.")[0]
        self.assertEqual(row["verdict"], "conflicting reference")
        self.assertEqual(len(row["evidence"]), 2)

    def test_paraphrase_and_addition(self):
        rows = check(POLICY, "Shipping costs nothing and delivery takes one day.")
        self.assertEqual([r["verdict"] for r in rows], ["supported", "unsupported"])
        self.assertEqual(rows[0]["evidence"], ["Shipping is free."])

    def test_time_limit(self):
        for days, verdict in [(14, "supported"), (40, "unsupported")]:
            answer = f"You can return items within {days} days."
            self.assertEqual(check(POLICY, answer)[0]["verdict"], verdict)

    def test_restricted_shipping(self):
        for policy in ["Shipping is free for members.", "Shipping is free but only for members."]:
            self.assertEqual(check(policy, "Shipping costs nothing.")[0]["verdict"], "unsupported")

    def test_omission(self):
        result = check(POLICY, "Shipping costs nothing.", ["Shipping is free.", "A receipt is required."])
        self.assertEqual(result["missing_required"], ["A receipt is required."])

    def test_unknown_requirement(self):
        with self.assertRaises(ValueError):
            check(POLICY, "Shipping is free.", ["Insurance is free."])

    def test_contraction(self):
        self.assertEqual(check(POLICY, "Shipping isn’t free.")[0]["verdict"], "contradicted")
