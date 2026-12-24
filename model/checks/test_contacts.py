import unittest

import contacts


class Findings(unittest.TestCase):
    NAMES = ["case_left", "ring", "throttle", "washer"]
    GAPS = {("case_left", "ring"): 0.0, ("ring", "throttle"): 0.04, ("case_left", "washer"): 0.1}

    def test_a_chain_of_contacts_holds_a_body(self):
        listed = {"held apart": {"washer": "running clearance"}, "contacts": ["case_left | ring", "ring | throttle"]}
        self.assertEqual(contacts.findings(self.NAMES, self.GAPS, listed), ([], []))

    def test_a_body_that_nothing_touches_is_a_fault(self):
        faults, new = contacts.findings(self.NAMES, self.GAPS, {"held apart": {}, "contacts": ["case_left | ring"]})
        self.assertEqual(faults, ["held by nothing: washer, 0.10 mm from case_left"])
        self.assertEqual(new, ["new contact: ring and throttle"])

    def test_a_listed_contact_that_opens_is_a_fault(self):
        gaps = {**self.GAPS, ("ring", "throttle"): 0.5}
        faults, _ = contacts.findings(self.NAMES, gaps, {"held apart": {"washer": ""}, "contacts": ["case_left | ring", "ring | throttle"]})
        self.assertEqual(faults, ["held by nothing: throttle, 0.50 mm from ring", "no longer touching: ring and throttle, 0.50 mm apart"])

    def test_a_reason_that_is_out_of_date_is_a_fault(self):
        faults, _ = contacts.findings(self.NAMES, self.GAPS, {"held apart": {"washer": "", "ring": ""}, "contacts": []})
        self.assertEqual(faults, ["listed as held apart, but it is joined on: ring"])


if __name__ == "__main__":
    unittest.main()
