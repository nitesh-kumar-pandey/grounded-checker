import unittest

from checker import check, classify_claim, claims_from


REFERENCE = "Customers may return unopened items within 30 days of purchase. Refunds are issued to the original payment method."


class CheckerTests(unittest.TestCase):
    def test_supported_claim(self):
        result = check(REFERENCE, "Customers may return unopened items within 30 days of purchase.")
        self.assertEqual([item["verdict"] for item in result], ["SUPPORTED"])

    def test_unsupported_claim(self):
        result = check(REFERENCE, "Shipping is always free.")
        self.assertEqual([item["verdict"] for item in result], ["NOT SUPPORTED"])

    def test_mixed_answer_splits_and_classifies_each_claim(self):
        result = check(REFERENCE, "Customers may return unopened items within 30 days of purchase. Shipping is always free.")
        self.assertEqual([item["verdict"] for item in result], ["SUPPORTED", "NOT SUPPORTED"])

    def test_in_between_claim_is_uncertain(self):
        result = check(REFERENCE, "Customers return all goods within 30 days for store credit.")
        self.assertEqual([item["verdict"] for item in result], ["UNCERTAIN"])

    def test_empty_content_claim_is_uncertain(self):
        self.assertEqual(classify_claim("It is", REFERENCE)["verdict"], "UNCERTAIN")

    def test_conjunction_clause_split(self):
        self.assertEqual(claims_from("Returns are allowed, but shipping is free."), ["Returns are allowed,", "shipping is free"])


if __name__ == "__main__":
    unittest.main()
