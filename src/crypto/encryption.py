"""
AES-256-GCM encryption service for secure password storage.

This module implements authenticated encryption using AES-256 in GCM mode,
providing both confidentiality and integrity protection.
"""

import logging
from dataclasses import dataclass
from typing import Union

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidTag

from .secure_random import SecureRandomGenerator

logger = logging.getLogger(__name__)


@dataclass
class EncryptedData:
    """Container for encrypted data and associated cryptographic parameters.

    Attributes:
        ciphertext: The encrypted data
        nonce: Unique nonce used for encryption (12 bytes for GCM)
        tag: Authentication tag for GCM mode (16 bytes)
        salt: Salt used for key derivation (32 bytes)
    """
    ciphertext: bytes
    nonce: bytes
    tag: bytes
    salt: bytes

    def to_bytes(self) -> bytes:
        """Serialize encrypted data to bytes for storage.

        Returns:
            Concatenated bytes: salt + nonce + tag + ciphertext
        """
        return self.salt + self.nonce + self.tag + self.ciphertext

    @classmethod
    def from_bytes(cls, data: bytes) -> "EncryptedData":
        """Deserialize encrypted data from bytes.

        Args:
            data: Concatenated bytes from to_bytes()

        Returns:
            EncryptedData instance

        Raises:
            ValueError: If data is too short or malformed
        """
        if len(data) < 60:  # 32 + 12 + 16 = 60 minimum
            raise ValueError("Invalid encrypted data: too short")

        salt = data[:32]
        nonce = data[32:44]
        tag = data[44:60]
        ciphertext = data[60:]

        return cls(
            ciphertext=ciphertext,
            nonce=nonce,
            tag=tag,
            salt=salt
        )


class EncryptionError(Exception):
    """Base exception for encryption-related errors."""
    pass


class DecryptionError(Exception):
    """Exception raised when decryption fails."""
    pass


class EncryptionService:
    """Provides AES-256-GCM authenticated encryption and decryption.

    This service uses AES-256 in Galois/Counter Mode (GCM) which provides:
    - Confidentiality: Data is encrypted and unreadable without the key
    - Integrity: Any tampering is detected via the authentication tag
    - Authenticity: Guarantees the data hasn't been modified

    Security properties:
    - 256-bit key strength
    - Unique nonce for each encryption (never reused)
    - 128-bit authentication tag
    - Resistant to padding oracle attacks (GCM doesn't use padding)
    """

    # Constants for AES-256-GCM
    KEY_SIZE = 32  # 256 bits
    NONCE_SIZE = 12  # 96 bits (recommended for GCM)
    TAG_SIZE = 16  # 128 bits

    def __init__(self, random_generator: SecureRandomGenerator = None):
        """Initialize the encryption service.

        Args:
            random_generator: Custom random generator (uses default if None)
        """
        self._random = random_generator or SecureRandomGenerator()
        logger.info("EncryptionService initialized")

    def encrypt(
        self,
        plaintext: Union[str, bytes],
        key: bytes
    ) -> EncryptedData:
        """Encrypt data using AES-256-GCM.

        Args:
            plaintext: Data to encrypt (string or bytes)
            key: 256-bit encryption key (32 bytes)

        Returns:
            EncryptedData containing ciphertext and crypto parameters

        Raises:
            EncryptionError: If encryption fails
            ValueError: If key size is invalid

        Example:
            >>> service = EncryptionService()
            >>> key = os.urandom(32)
            >>> encrypted = service.encrypt("my password", key)
            >>> len(encrypted.ciphertext)
            11
        """
        if len(key) != self.KEY_SIZE:
            raise ValueError(f"Key must be {self.KEY_SIZE} bytes, got {len(key)}")

        try:
            # Convert string to bytes if necessary
            if isinstance(plaintext, str):
                plaintext = plaintext.encode('utf-8')

            # Generate unique nonce (MUST be unique for each encryption)
            nonce = self._random.generate_bytes(self.NONCE_SIZE)

            # Create cipher with AES-256-GCM
            cipher = Cipher(
                algorithms.AES(key),
                modes.GCM(nonce),
                backend=default_backend()
            )

            # Encrypt
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()

            # Get authentication tag
            tag = encryptor.tag

            logger.debug("Data encrypted successfully")

            return EncryptedData(
                ciphertext=ciphertext,
                nonce=nonce,
                tag=tag,
                salt=b''  # Salt will be set by caller if needed
            )

        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise EncryptionError(f"Failed to encrypt data: {e}") from e

    def decrypt(
        self,
        encrypted_data: EncryptedData,
        key: bytes
    ) -> bytes:
        """Decrypt data using AES-256-GCM.

        Args:
            encrypted_data: EncryptedData object containing ciphertext and parameters
            key: 256-bit decryption key (must match encryption key)

        Returns:
            Decrypted plaintext as bytes

        Raises:
            DecryptionError: If decryption or authentication fails
            ValueError: If key size is invalid

        Security Note:
            If the authentication tag doesn't match, InvalidTag exception
            is raised, indicating the data has been tampered with or
            the wrong key was used.
        """
        if len(key) != self.KEY_SIZE:
            raise ValueError(f"Key must be {self.KEY_SIZE} bytes, got {len(key)}")

        try:
            # Create cipher with AES-256-GCM
            cipher = Cipher(
                algorithms.AES(key),
                modes.GCM(encrypted_data.nonce, encrypted_data.tag),
                backend=default_backend()
            )

            # Decrypt
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(encrypted_data.ciphertext) + decryptor.finalize()

            logger.debug("Data decrypted successfully")

            return plaintext

        except InvalidTag:
            # Authentication failed - data was tampered with or wrong key
            logger.warning("Decryption failed: Invalid authentication tag")
            raise DecryptionError(
                "Authentication failed: data may have been tampered with or wrong key used"
            )
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise DecryptionError(f"Failed to decrypt data: {e}") from e

    def decrypt_to_string(
        self,
        encrypted_data: EncryptedData,
        key: bytes
    ) -> str:
        """Decrypt data and return as UTF-8 string.

        Args:
            encrypted_data: EncryptedData object
            key: Decryption key

        Returns:
            Decrypted data as string

        Raises:
            DecryptionError: If decryption fails or data is not valid UTF-8
        """
        try:
            plaintext_bytes = self.decrypt(encrypted_data, key)
            return plaintext_bytes.decode('utf-8')
        except UnicodeDecodeError as e:
            raise DecryptionError(f"Decrypted data is not valid UTF-8: {e}") from e
