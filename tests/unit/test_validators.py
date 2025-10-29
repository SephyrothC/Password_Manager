"""
Unit tests for password validators.
"""

import pytest
from src.utils.validators import PasswordValidator, URLValidator


class TestPasswordValidator:
    """Tests for PasswordValidator."""

    @pytest.fixture
    def validator(self):
        """Create a password validator instance."""
        return PasswordValidator()

    def test_calculate_entropy_simple(self, validator):
        """Test entropy calculation for simple password."""
        entropy = validator.calculate_entropy("password123")

        # Should have lowercase and digits
        # charset size = 26 + 10 = 36
        # entropy = 11 * log2(36) ≈ 56.9
        assert entropy > 50

    def test_calculate_entropy_complex(self, validator):
        """Test entropy calculation for complex password."""
        entropy = validator.calculate_entropy("MyP@ssw0rd!")

        # Should have uppercase, lowercase, digits, special
        # charset size = 26 + 26 + 10 + 32 = 94
        # entropy = 11 * log2(94) ≈ 72
        assert entropy > 70

    def test_validate_strong_password(self, validator):
        """Test validation of a strong password."""
        result = validator.validate(
            "MyStr0ng!P@ssw0rd",
            check_hibp=False,  # Skip HIBP to avoid network calls
            check_common=False
        )

        assert result["is_valid"] is True
        assert result["entropy"] > 50
        assert len(result["issues"]) == 0

    def test_validate_weak_password(self, validator):
        """Test validation of a weak password."""
        result = validator.validate(
            "weak",
            check_hibp=False,
            check_common=False
        )

        assert result["is_valid"] is False
        assert len(result["issues"]) > 0

    def test_validate_minimum_length(self, validator):
        """Test that passwords below minimum length are rejected."""
        result = validator.validate(
            "short",
            check_hibp=False,
            check_common=False
        )

        assert result["is_valid"] is False
        assert any("at least" in issue.lower() for issue in result["issues"])

    def test_composition_analysis(self, validator):
        """Test character composition analysis."""
        result = validator.validate(
            "Test123!Pass",
            check_hibp=False,
            check_common=False
        )

        comp = result["composition"]
        assert comp["has_lowercase"] is True
        assert comp["has_uppercase"] is True
        assert comp["has_digits"] is True
        assert comp["has_special"] is True

    def test_empty_password(self, validator):
        """Test entropy of empty password."""
        entropy = validator.calculate_entropy("")
        assert entropy == 0.0


class TestURLValidator:
    """Tests for URLValidator."""

    def test_validate_valid_url(self):
        """Test validation of valid URLs."""
        assert URLValidator.validate("https://example.com") is True
        assert URLValidator.validate("http://www.example.com/path") is True
        assert URLValidator.validate("https://example.com:8080") is True

    def test_validate_invalid_url(self):
        """Test validation of invalid URLs."""
        assert URLValidator.validate("not-a-url") is False
        assert URLValidator.validate("") is False
        assert URLValidator.validate("just text") is False

    def test_normalize_url(self):
        """Test URL normalization."""
        assert URLValidator.normalize("example.com") == "https://example.com"
        assert URLValidator.normalize("http://example.com") == "http://example.com"
        assert URLValidator.normalize("https://example.com") == "https://example.com"

    def test_extract_domain(self):
        """Test domain extraction."""
        assert URLValidator.extract_domain("https://www.example.com/path") == "www.example.com"
        assert URLValidator.extract_domain("http://example.com:8080") == "example.com:8080"
        assert URLValidator.extract_domain("invalid") is None
