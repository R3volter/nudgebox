"""Tests for inbox routes."""

import pytest


def test_create_inbox_entry(client):
    """Test creating an inbox entry."""
    entry_data = {
        "title": "Test Entry",
        "content": "This is a test entry",
        "entry_type": "note"
    }

    response = client.post("/api/inbox/", json=entry_data)
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == entry_data["title"]
    assert data["is_archived"] == False
    assert "id" in data


def test_list_inbox_entries(client):
    """Test listing inbox entries."""
    # Create entries
    for i in range(3):
        client.post("/api/inbox/", json={
            "title": f"Entry {i}",
            "content": f"Content {i}"
        })

    response = client.get("/api/inbox/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3


def test_archive_inbox_entry(client):
    """Test archiving an inbox entry."""
    # Create entry
    response = client.post("/api/inbox/", json={
        "title": "Entry to archive",
        "content": "Test content"
    })
    entry_id = response.json()["id"]

    # Archive entry
    response = client.post(f"/api/inbox/{entry_id}/archive")
    assert response.status_code == 200

    # Verify archived
    response = client.get(f"/api/inbox/{entry_id}")
    assert response.json()["is_archived"] == True


def test_delete_inbox_entry(client):
    """Test deleting an inbox entry."""
    # Create entry
    response = client.post("/api/inbox/", json={
        "title": "Entry to delete",
        "content": "Test"
    })
    entry_id = response.json()["id"]

    # Delete entry
    response = client.delete(f"/api/inbox/{entry_id}")
    assert response.status_code == 200

    # Verify deletion
    response = client.get(f"/api/inbox/{entry_id}")
    assert response.status_code == 404
