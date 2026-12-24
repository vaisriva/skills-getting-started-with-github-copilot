import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {"Chess Club": {"participants": ["student@example.com", "other@example.com", "student@example.com"]}},
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_all_entries_and_allows_signing_up_again(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])

        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com", "student@example.com"])

    def test_unregister_missing_participant_leaves_existing_signups_unchanged(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student is not signed up for this activity")
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["student@example.com", "other@example.com", "student@example.com"],
        )

    def test_unregister_missing_activity(self):
        response = self.client.delete(
            "/activities/Missing/signup", params={"email": "student@example.com"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")


if __name__ == "__main__":
    unittest.main()
