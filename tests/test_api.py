from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    test_activities = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@example.com"],
        }
    }
    with patch.dict(activities, test_activities, clear=True), TestClient(app) as client:
        yield client


def test_root_redirects_to_the_website(client):
    expected_location = "/static/index.html"

    response = client.get("/", follow_redirects=False)
    destination = client.get(expected_location)

    assert response.status_code == 307
    assert response.headers["location"] == expected_location
    assert destination.status_code == 200


def test_list_activities_returns_activity_details(client):
    expected_activities = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@example.com"],
        }
    }

    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant_to_activity_listing(client):
    email = "new+chess@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    listing = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": "Signed up new+chess@example.com for Chess Club"}
    assert listing.json()["Chess Club"]["participants"] == [
        "existing@example.com",
        "new+chess@example.com",
    ]


def test_duplicate_signup_is_rejected_without_changing_participants(client):
    email = "existing@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Chess Club"]["participants"] == ["existing@example.com"]


def test_signup_for_missing_activity_is_rejected(client):
    email = "new@example.com"

    response = client.post("/activities/Missing/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities["Chess Club"]["participants"] == ["existing@example.com"]


def test_signup_without_email_is_rejected(client):
    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == ["existing@example.com"]
