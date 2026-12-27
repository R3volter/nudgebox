"""Tests for dashboard routes."""

import pytest
from datetime import datetime, timedelta


def test_get_dashboard_data(client):
    """Test getting dashboard data."""
    # Create some test data
    client.post("/api/tasks/", json={
        "title": "Task 1",
        "priority": "high",
        "due_date": datetime.utcnow().isoformat()
    })

    client.post("/api/inbox/", json={
        "title": "Inbox entry",
        "content": "Test"
    })

    client.post("/api/reminders/", json={
        "title": "Reminder",
        "remind_at": (datetime.utcnow() + timedelta(days=1)).isoformat()
    })

    # Get dashboard
    response = client.get("/api/dashboard/")
    assert response.status_code == 200

    data = response.json()
    assert "stats" in data
    assert "tasks_due_today" in data
    assert "recent_activity" in data

    # Verify stats
    stats = data["stats"]
    assert stats["total_tasks"] >= 1
    assert stats["inbox_count"] >= 1
    assert stats["total_reminders"] >= 1


def test_dashboard_stats_accuracy(client):
    """Test that dashboard stats are accurate."""
    # Create specific data
    for i in range(3):
        client.post("/api/tasks/", json={
            "title": f"Task {i}",
            "priority": "medium"
        })

    response = client.get("/api/dashboard/")
    data = response.json()

    assert data["stats"]["total_tasks"] == 3
