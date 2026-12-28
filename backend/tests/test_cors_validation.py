"""Test CORS origin validation and rejection of invalid origins."""
import pytest
from pathlib import Path


class TestCORSValidation:
    """Test CORS configuration and validation methods."""

    def test_valid_http_origin(self):
        """Test that valid HTTP origins are accepted."""
        from app.config import settings
        
        # Should accept valid HTTP origins
        assert settings.validate_cors_origin("http://localhost:5173") is True
        assert settings.validate_cors_origin("http://localhost:3000") is True

    def test_valid_https_origin(self):
        """Test that valid HTTPS origins are accepted."""
        from app.config import settings
        
        # Should accept valid HTTPS origins
        assert settings.validate_cors_origin("https://example.com") is True
        assert settings.validate_cors_origin("https://trusted-site.org") is True

    def test_wildcard_origin_rejected(self):
        """Test that wildcard (*) origins are rejected."""
        from app.config import settings
        
        # Wildcard should be rejected
        assert settings.validate_cors_origin("*") is False

    def test_empty_origin_rejected(self):
        """Test that empty strings are rejected."""
        from app.config import settings
        
        assert settings.validate_cors_origin("") is False
        assert settings.validate_cors_origin(None) is False

    def test_file_protocol_rejected(self):
        """Test that file:// protocol origins are rejected."""
        from app.config import settings
        
        assert settings.validate_cors_origin("file:///etc/passwd") is False

    def test_invalid_scheme_rejected(self):
        """Test that invalid schemes like ftp:// are rejected."""
        from app.config import settings
        
        assert settings.validate_cors_origin("ftp://example.com") is False

    def test_malformed_url_rejected(self):
        """Test that malformed URLs are rejected."""
        from app.config import settings
        
        assert settings.validate_cors_origin("not-a-valid-url") is False

    def test_cors_origins_list_excludes_wildcard(self):
        """Test that cors_origins_list property excludes invalid origins."""
        from app.config import settings
        
        # The list should only contain valid, non-wildcard origins
        for origin in settings.cors_origins_list:
            assert origin != "*"
            assert not origin.startswith("file://")

    def test_cors_origins_list_only_http_https(self):
        """Test that cors_origins_list only contains http/https schemes."""
        from app.config import settings
        
        for origin in settings.cors_origins_list:
            parsed = urlparse(origin) if hasattr(__import__('urllib.parse'), 'urlparse') else None
            # Should only contain http or https
            assert origin.startswith("http")

    def test_max_file_size_mb_exists(self):
        """Test that max_file_size_mb setting exists."""
        from app.config import settings
        
        assert hasattr(settings, "max_file_size_mb")
        assert isinstance(settings.max_file_size_mb, int)
        assert settings.max_file_size_mb > 0

    def test_max_image_width_exists(self):
        """Test that max_image_width setting exists."""
        from app.config import settings
        
        assert hasattr(settings, "max_image_width")
        assert isinstance(settings.max_image_width, int)
        assert settings.max_image_width > 0

    def test_max_image_height_exists(self):
        """Test that max_image_height setting exists."""
        from app.config import settings
        
        assert hasattr(settings, "max_image_height")
        assert isinstance(settings.max_image_height, int)
        assert settings.max_image_height > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
