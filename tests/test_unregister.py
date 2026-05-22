import pytest
from fastapi.testclient import TestClient


class TestUnregisterFromActivity:
    """Test suite for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_unregister_successful(self, client: TestClient):
        """
        AAA Test: Student successfully unregisters from an activity
        Arrange: Set up activity with participant
        Act: DELETE unregister request
        Assert: Verify response and participant removed
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == f"Unregistered {email} from {activity_name}"
        assert email not in client.app.activities[activity_name]["participants"]

    def test_unregister_not_registered_error(self, client: TestClient):
        """
        AAA Test: Student tries to unregister when not registered
        Arrange: Set up activity without target student
        Act: DELETE unregister request for non-registered student
        Assert: Verify 400 error
        """
        # Arrange
        activity_name = "Art Club"  # Has no participants
        email = "noone@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "Student is not registered" in data["detail"]

    def test_unregister_activity_not_found_error(self, client: TestClient):
        """
        AAA Test: Student tries to unregister from non-existent activity
        Arrange: Set up test data
        Act: DELETE unregister request with invalid activity name
        Assert: Verify 404 error
        """
        # Arrange
        invalid_activity = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{invalid_activity}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "Activity not found" in data["detail"]

    def test_unregister_preserves_other_participants(self, client: TestClient):
        """
        AAA Test: Verify removing one participant doesn't affect others
        Arrange: Set up activity with multiple participants
        Act: Unregister one student
        Assert: Verify other participants remain
        """
        # Arrange
        activity_name = "Chess Club"
        email_to_remove = "michael@mergington.edu"
        email_to_keep = "daniel@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email_to_remove}
        )
        
        # Assert
        assert response.status_code == 200
        participants = client.app.activities[activity_name]["participants"]
        assert email_to_remove not in participants
        assert email_to_keep in participants
        assert len(participants) == 1
