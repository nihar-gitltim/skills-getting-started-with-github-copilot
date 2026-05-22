import pytest
from fastapi.testclient import TestClient


class TestSignupForActivity:
    """Test suite for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_successful(self, client: TestClient):
        """
        AAA Test: Student successfully signs up for an activity
        Arrange: Set up test data with empty participant list
        Act: POST signup request
        Assert: Verify response, message, and participant added
        """
        # Arrange
        activity_name = "Art Club"
        email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == f"Signed up {email} for {activity_name}"
        assert email in client.app.activities[activity_name]["participants"]

    def test_signup_duplicate_registration_error(self, client: TestClient):
        """
        AAA Test: Student tries to sign up twice for same activity
        Arrange: Set up activity with existing participant
        Act: POST signup request with already-registered email
        Assert: Verify 400 error and appropriate message
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already registered
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "Student already signed up" in data["detail"]

    def test_signup_activity_not_found_error(self, client: TestClient):
        """
        AAA Test: Student tries to sign up for non-existent activity
        Arrange: Set up test data
        Act: POST signup request with invalid activity name
        Assert: Verify 404 error
        """
        # Arrange
        invalid_activity = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{invalid_activity}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "Activity not found" in data["detail"]

    def test_signup_multiple_students_same_activity(self, client: TestClient):
        """
        AAA Test: Verify different students can sign up for same activity
        Arrange: Set up activity with some participants
        Act: Sign up two different students
        Assert: Verify both added and count increases
        """
        # Arrange
        activity_name = "Art Club"
        student1 = "student1@mergington.edu"
        student2 = "student2@mergington.edu"
        
        # Act
        response1 = client.post(f"/activities/{activity_name}/signup", params={"email": student1})
        response2 = client.post(f"/activities/{activity_name}/signup", params={"email": student2})
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        participants = client.app.activities[activity_name]["participants"]
        assert student1 in participants
        assert student2 in participants
        assert len(participants) == 2
