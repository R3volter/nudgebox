"""Tests for task routes."""

import pytest
from datetime import datetime, timedelta


def test_create_task(client):
    """Test creating a task."""
    task_data = {
        "title": "Test Task",
        "description": "This is a test task",
        "priority": "high",
        "due_date": (datetime.utcnow() + timedelta(days=1)).isoformat()
    }

    response = client.post("/api/tasks/", json=task_data)
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["priority"] == task_data["priority"]
    assert data["status"] == "pending"
    assert "id" in data


def test_list_tasks(client):
    """Test listing tasks."""
    # Create some tasks
    for i in range(3):
        client.post("/api/tasks/", json={
            "title": f"Task {i}",
            "priority": "medium"
        })

    response = client.get("/api/tasks/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3


def test_complete_task(client):
    """Test completing a task."""
    # Create task
    response = client.post("/api/tasks/", json={
        "title": "Task to complete",
        "priority": "low"
    })
    task_id = response.json()["id"]

    # Complete task
    response = client.post(f"/api/tasks/{task_id}/complete")
    assert response.status_code == 200

    # Verify status
    response = client.get(f"/api/tasks/{task_id}")
    assert response.json()["status"] == "completed"


def test_delete_task(client):
    """Test deleting a task."""
    # Create task
    response = client.post("/api/tasks/", json={
        "title": "Task to delete",
        "priority": "medium"
    })
    task_id = response.json()["id"]

    # Delete task
    response = client.delete(f"/api/tasks/{task_id}")
    assert response.status_code == 200

    # Verify deletion
    response = client.get(f"/api/tasks/{task_id}")
    assert response.status_code == 404
