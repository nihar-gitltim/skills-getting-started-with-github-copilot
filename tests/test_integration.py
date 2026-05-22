import pytest
from fastapi.testclient import TestClient


class TestIntegrationWorkflows:
    """Integration tests for multi-step workflows"""

    def test_signup_unregister_signup_again(self, client: TestClient):
        """
        AAA Test: Student can sign up, unregister, and sign up again
        Arrange: Set up activity data
        Act: Signup → Unregister → Signup again
        Assert: All operations succeed and final state is correct
        """
        # Arrange
        activity_name = "Art Club"
        email = "student@mergington.edu"
        
        # Act - Step 1: Sign up
        signup_response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - Step 1
        assert signup_response1.status_code == 200
        assert email in client.app.activities[activity_name]["participants"]
        
        # Act - Step 2: Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert - Step 2
        assert unregister_response.status_code == 200
        assert email not in client.app.activities[activity_name]["participants"]
        
        # Act - Step 3: Sign up again
        signup_response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - Step 3
        assert signup_response2.status_code == 200
        assert email in client.app.activities[activity_name]["participants"]

    def test_multiple_students_concurrent_signups(self, client: TestClient):
        """
        AAA Test: Multiple students can sign up for same activity
        Arrange: Set up activity with some participants
        Act: Multiple students sign up
        Assert: All successfully added to participants list
        """
        # Arrange
        activity_name = "Programming Class"
        new_students = ["alice@mergington.edu", "bob@mergington.edu", "charlie@mergington.edu"]
        initial_count = len(client.app.activities[activity_name]["participants"])
        
        # Act
        responses = [
            client.post(f"/activities/{activity_name}/signup", params={"email": email})
            for email in new_students
        ]
        
        # Assert
        assert all(response.status_code == 200 for response in responses)
        final_count = len(client.app.activities[activity_name]["participants"])
        assert final_count == initial_count + len(new_students)
        for student in new_students:
            assert student in client.app.activities[activity_name]["participants"]

    def test_signup_after_another_unregister(self, client: TestClient):
        """
        AAA Test: Verify signup slot becomes available when another student unregisters
        Arrange: Set up activity with participants
        Act: Unregister one student, then sign up new student
        Assert: New student successfully takes the freed spot
        """
        # Arrange
        activity_name = "Chess Club"
        existing_student = "michael@mergington.edu"
        new_student = "newstudent@mergington.edu"
        
        # Act - Step 1: Unregister existing student
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": existing_student}
        )
        
        # Assert - Step 1
        assert unregister_response.status_code == 200
        
        # Act - Step 2: Sign up new student
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_student}
        )
        
        # Assert - Step 2
        assert signup_response.status_code == 200
        participants = client.app.activities[activity_name]["participants"]
        assert existing_student not in participants
        assert new_student in participants
