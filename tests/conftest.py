import pytest
from copy import deepcopy
from fastapi.testclient import TestClient
from src import app as app_module


@pytest.fixture
def sample_activities():
    """
    Fixture that provides test activity data.
    Mimics the structure of activities in app.py
    """
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu"]
        },
        "Art Club": {
            "description": "Explore drawing, painting, and mixed media projects",
            "schedule": "Mondays, 3:30 PM - 5:00 PM",
            "max_participants": 18,
            "participants": []
        }
    }


@pytest.fixture
def client(sample_activities, monkeypatch):
    """
    Fixture that provides a TestClient for the FastAPI app with fresh test data.
    Arrange: Use monkeypatch to replace module-level activities with deep copy of sample_activities
    """
    # Use monkeypatch to replace module-level activities variable with a fresh copy for each test
    test_activities = deepcopy(sample_activities)
    monkeypatch.setattr(app_module, "activities", test_activities)
    return TestClient(app_module.app)
