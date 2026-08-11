import unittest

from digest import subscribers_for_digest


class DigestDecisionTest(unittest.TestCase):
    def test_only_active_subscribers_without_this_weeks_digest_are_selected(self):
        subscribers = [
            {"email": "new@example.com", "active": True, "last_digest": 17},
            {"email": "current@example.com", "active": True, "last_digest": 18},
            {"email": "paused@example.com", "active": False, "last_digest": 12},
        ]
        selected = subscribers_for_digest(subscribers, 18)
        self.assertEqual([item["email"] for item in selected], ["new@example.com"])


if __name__ == "__main__":
    unittest.main()
