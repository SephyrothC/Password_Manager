"""
Unit tests for encryption service.
"""

import pytest
from src.crypto.encryption import EncryptionService, EncryptedData, EncryptionError, DecryptionError
from src.crypto.secure_random import SecureRandomGenerator


class TestEncryptionService:
    """Tests for EncryptionService."""

    @pytest.fixture
    def service(self):
        """Create an encryption service instance."""
        return EncryptionService()

    @pytest.fixture
    def key(self):
        """Generate a test key."""
        gen = SecureRandomGenerator()
        return gen.generate_bytes(32)

    def test_encrypt_decrypt_roundtrip(self, service, key):
        """Test that encrypt-decrypt returns original plaintext."""
        plaintext = "MySecretPassword123!"

        encrypted = service.encrypt(plaintext, key)
        decrypted = service.decrypt(encrypted, key)

        assert decrypted.decode('utf-8') == plaintext

    def test_encrypt_produces_different_ciphertexts(self, service, key):
        """Test that encrypting the same plaintext twice produces different ciphertexts (unique nonce)."""
        plaintext = "SameText"

        encrypted1 = service.encrypt(plaintext, key)
        encrypted2 = service.encrypt(plaintext, key)

        # Nonces should be different
        assert encrypted1.nonce != encrypted2.nonce
        # Ciphertexts should be different
        assert encrypted1.ciphertext != encrypted2.ciphertext

    def test_decrypt_with_wrong_key_fails(self, service, key):
        """Test that decryption fails with wrong key."""
        plaintext = "Secret"
        wrong_key = SecureRandomGenerator().generate_bytes(32)

        encrypted = service.encrypt(plaintext, key)

        with pytest.raises(DecryptionError):
            service.decrypt(encrypted, wrong_key)

    def test_invalid_key_size_raises_error(self, service):
        """Test that invalid key size raises ValueError."""
        short_key = b"tooshort"

        with pytest.raises(ValueError):
            service.encrypt("test", short_key)

    def test_tampered_ciphertext_fails(self, service, key):
        """Test that tampering with ciphertext causes decryption to fail."""
        plaintext = "Original"

        encrypted = service.encrypt(plaintext, key)

        # Tamper with ciphertext
        tampered = EncryptedData(
            ciphertext=encrypted.ciphertext + b"tampered",
            nonce=encrypted.nonce,
            tag=encrypted.tag,
            salt=encrypted.salt
        )

        with pytest.raises(DecryptionError):
            service.decrypt(tampered, key)

    def test_encrypt_bytes(self, service, key):
        """Test encrypting bytes."""
        plaintext_bytes = b"Binary data \x00\x01\x02"

        encrypted = service.encrypt(plaintext_bytes, key)
        decrypted = service.decrypt(encrypted, key)

        assert decrypted == plaintext_bytes

    def test_encrypted_data_serialization(self, service, key):
        """Test EncryptedData to_bytes and from_bytes."""
        plaintext = "Test"

        encrypted = service.encrypt(plaintext, key)

        # Serialize
        serialized = encrypted.to_bytes()

        # Deserialize
        deserialized = EncryptedData.from_bytes(serialized)

        # Decrypt using deserialized data
        decrypted = service.decrypt(deserialized, key)

        assert decrypted.decode('utf-8') == plaintext
