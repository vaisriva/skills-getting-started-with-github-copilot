from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    test_activities = {
        "Chess Club": {
            "participants": ["student@example.com", "other@example.com", "student@example.com"]
        }
    }
    with patch.dict(activities, test_activities, clear=True), TestClient(app) as client:
        yield client


def test_unregister_removes_all_entries_and_allows_signing_up_again(client):
    email = "student@example.com"

    unregister_response = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    participants_after_unregister = activities["Chess Club"]["participants"].copy()
    signup_response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert unregister_response.status_code == 200
    assert participants_after_unregister == ["other@example.com"]
    assert signup_response.status_code == 200
    assert activities["Chess Club"]["participants"] == ["other@example.com", "student@example.com"]


def test_unregister_missing_participant_leaves_existing_signups_unchanged(client):
    email = "missing@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activities["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        "student@example.com",
    ]


def test_unregister_missing_activity(client):
    email = "student@example.com"

    response = client.delete("/activities/Missing/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_without_email_is_rejected(client):
    response = client.delete("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        "student@example.com",
    ]
