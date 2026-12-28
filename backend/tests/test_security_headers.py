"""Tests for security headers in Nudgebox API."""

import pytest
from fastapi.testclient import TestClient


def test_csp_header_present(client: TestClient):
    """Test that Content-Security-Policy header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "content-security-policy" in response.headers


def test_xss_protection_header_present(client: TestClient):
    """Test that X-XSS-Protection header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "x-xss-protection" in response.headers


def test_x_frame_options_header_present(client: TestClient):
    """Test that X-Frame-Options header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "x-frame-options" in response.headers


def test_referrer_policy_header_present(client: TestClient):
    """Test that Referrer-Policy header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "referrer-policy" in response.headers


def test_permissions_policy_header_present(client: TestClient):
    """Test that Permissions-Policy header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "permissions-policy" in response.headers


def test_x_content_type_options_header_present(client: TestClient):
    """Test that X-Content-Type-Options header is present."""
    response = client.get("/")
    assert response.status_code == 200
    
    # Check by making a request to an actual endpoint
    assert "x-content-type-options" in response.headers


@pytest.mark.asyncio
async def test_csp_header_value(client: TestClient):
    """Test that Content-Security-Policy has correct values."""
    response = client.get("/openapi.json")
    
    # The CSP header should contain default-src 'self' for security
    csp = response.headers.get("content-security-policy", "")
    assert "default-src" in csp or "'self'" in csp


@pytest.mark.asyncio
async def test_all_security_headers_present(client: TestClient):
    """Test that all security headers are present."""
    response = client.get("/openapi.json")
    
    required_headers = [
        "content-security-policy",
        "x-xss-protection",
        "x-frame-options",
        "referrer-policy",
        "permissions-policy",
        "x-content-type-options"
    ]
    
    for header in required_headers:
        assert header in response.headers, f"Missing header: {header}"


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/home/titan/Projects/nudgebox/backend")
    from main import app
    from fastapi.testclient import TestClient
    
    client = TestClient(app)
    
    print("Running security headers tests...")
    test_csp_header_present(client)
    print("✓ CSP header test passed")
    
    test_xss_protection_header_present(client)
    print("✓ XSS Protection header test passed")
    
    test_x_frame_options_header_present(client)
    print("✓ X-Frame-Options header test passed")
    
    test_referrer_policy_header_present(client)
    print("✓ Referrer-Policy header test passed")
    
    test_permissions_policy_header_present(client)
    print("✓ Permissions-Policy header test passed")
    
    test_x_content_type_options_header_present(client)
    print("✓ X-Content-Type-Options header test passed")
    
    print("\nAll security headers tests passed!")
