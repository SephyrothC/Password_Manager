"""
Unit tests for key derivation service.
"""

import pytest
from src.crypto.key_derivation import KeyDerivationService


class TestKeyDerivationService:
    """Tests for KeyDerivationService."""

    @pytest.fixture
    def service(self):
        """Create a KDF service with lower iterations for faster tests."""
        return KeyDerivationService(iterations=100_000)

    def test_derive_key_produces_correct_length(self, service):
        """Test that derived key has correct length."""
        key, salt = service.derive_key("password123")

        assert len(key) == 32  # Default key length
        assert len(salt) == 32  # Default salt length

    def test_same_password_different_salts_different_keys(self, service):
        """Test that same password with different salts produces different keys."""
        password = "SamePassword"

        key1, salt1 = service.derive_key(password)
        key2, salt2 = service.derive_key(password)

        assert salt1 != salt2
        assert key1 != key2

    def test_same_password_same_salt_same_key(self, service):
        """Test that same password with same salt produces same key."""
        password = "TestPassword"

        key1, salt = service.derive_key(password)
        key2, _ = service.derive_key(password, salt=salt)

        assert key1 == key2

    def test_verify_password_correct(self, service):
        """Test password verification with correct password."""
        password = "CorrectPassword"

        key, salt = service.derive_key(password)

        assert service.verify_password(password, key, salt) is True

    def test_verify_password_incorrect(self, service):
        """Test password verification with incorrect password."""
        correct_password = "CorrectPassword"
        wrong_password = "WrongPassword"

        key, salt = service.derive_key(correct_password)

        assert service.verify_password(wrong_password, key, salt) is False

    def test_empty_password_raises_error(self, service):
        """Test that empty password raises ValueError."""
        with pytest.raises(ValueError):
            service.derive_key("")

    def test_iterations_below_minimum_raises_error(self):
        """Test that iterations below minimum raises ValueError."""
        with pytest.raises(ValueError):
            KeyDerivationService(iterations=50_000)

    def test_custom_key_length(self, service):
        """Test deriving key with custom length."""
        key, salt = service.derive_key("password", key_length=64)

        assert len(key) == 64
