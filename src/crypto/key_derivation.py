"""
Key derivation functions for secure password-based cryptography.

This module implements PBKDF2-HMAC-SHA256 for deriving encryption keys
from user passwords, with configurable iteration counts for security.
"""

import hashlib
import logging
from typing import Optional

from .secure_random import SecureRandomGenerator

logger = logging.getLogger(__name__)


class KeyDerivationService:
    """Provides secure key derivation from passwords using PBKDF2.

    PBKDF2 (Password-Based Key Derivation Function 2) is designed to be
    computationally expensive, making brute-force attacks more difficult.

    Security considerations:
    - Uses HMAC-SHA256 as the pseudorandom function
    - Minimum 100,000 iterations (NIST recommendation from 2017)
    - Recommended 200,000+ iterations for 2024
    - Unique salt for each password/key derivation
    - Resistant to rainbow table attacks
    """

    # Security constants
    DEFAULT_ITERATIONS = 200_000  # Recommended for 2024
    MIN_ITERATIONS = 100_000  # Absolute minimum (NIST SP 800-63B)
    SALT_SIZE = 32  # 256 bits

    def __init__(
        self,
        iterations: int = DEFAULT_ITERATIONS,
        random_generator: Optional[SecureRandomGenerator] = None
    ):
        """Initialize the key derivation service.

        Args:
            iterations: Number of PBKDF2 iterations (min 100,000)
            random_generator: Custom random generator (uses default if None)

        Raises:
            ValueError: If iterations < MIN_ITERATIONS
        """
        if iterations < self.MIN_ITERATIONS:
            raise ValueError(
                f"Iterations must be at least {self.MIN_ITERATIONS} for security. "
                f"Got {iterations}."
            )

        self._iterations = iterations
        self._random = random_generator or SecureRandomGenerator()

        logger.info(
            f"KeyDerivationService initialized with {iterations} iterations"
        )

    def derive_key(
        self,
        password: str,
        salt: Optional[bytes] = None,
        key_length: int = 32
    ) -> tuple[bytes, bytes]:
        """Derive a cryptographic key from a password.

        Uses PBKDF2-HMAC-SHA256 to derive a key suitable for encryption.
        If no salt is provided, a new random salt is generated.

        Args:
            password: The password to derive the key from
            salt: Optional salt (generated if None)
            key_length: Desired key length in bytes (default 32 for AES-256)

        Returns:
            Tuple of (derived_key, salt) where:
            - derived_key: The derived encryption key
            - salt: The salt used (either provided or generated)

        Raises:
            ValueError: If password is empty or key_length is invalid

        Example:
            >>> kdf = KeyDerivationService()
            >>> key, salt = kdf.derive_key("MyPassword123!")
            >>> len(key)
            32
            >>> len(salt)
            32

        Security Notes:
            - NEVER reuse the same salt for different passwords
            - Store the salt alongside encrypted data
            - The salt doesn't need to be kept secret
            - Higher iterations = more security but slower performance
        """
        if not password:
            raise ValueError("Password cannot be empty")

        if key_length < 16:
            raise ValueError("Key length must be at least 16 bytes")

        # Generate salt if not provided
        if salt is None:
            salt = self._random.generate_bytes(self.SALT_SIZE)
            logger.debug("Generated new salt for key derivation")
        elif len(salt) < 16:
            raise ValueError("Salt must be at least 16 bytes")

        try:
            # Derive key using PBKDF2-HMAC-SHA256
            key = hashlib.pbkdf2_hmac(
                hash_name='sha256',
                password=password.encode('utf-8'),
                salt=salt,
                iterations=self._iterations,
                dklen=key_length
            )

            logger.debug(f"Key derived successfully ({key_length} bytes)")

            return key, salt

        except Exception as e:
            logger.error(f"Key derivation failed: {e}")
            raise

    def verify_password(
        self,
        password: str,
        stored_key: bytes,
        salt: bytes,
        key_length: int = 32
    ) -> bool:
        """Verify a password against a stored derived key.

        This is a timing-safe comparison to prevent timing attacks.

        Args:
            password: The password to verify
            stored_key: The previously derived key to compare against
            salt: The salt used in the original derivation
            key_length: Key length used in original derivation

        Returns:
            True if password matches, False otherwise

        Example:
            >>> kdf = KeyDerivationService()
            >>> password = "MyPassword123!"
            >>> key, salt = kdf.derive_key(password)
            >>> kdf.verify_password(password, key, salt)
            True
            >>> kdf.verify_password("WrongPassword", key, salt)
            False
        """
        try:
            # Derive key from provided password
            derived_key, _ = self.derive_key(password, salt, key_length)

            # Timing-safe comparison
            return self._compare_digest(derived_key, stored_key)

        except Exception as e:
            logger.warning(f"Password verification failed: {e}")
            return False

    @staticmethod
    def _compare_digest(a: bytes, b: bytes) -> bool:
        """Timing-safe comparison of two byte sequences.

        Uses hmac.compare_digest() to prevent timing attacks where an
        attacker could learn information about the secret by measuring
        how long comparisons take.

        Args:
            a: First byte sequence
            b: Second byte sequence

        Returns:
            True if sequences are equal, False otherwise
        """
        import hmac
        return hmac.compare_digest(a, b)

    @property
    def iterations(self) -> int:
        """Get the current iteration count."""
        return self._iterations

    def estimate_derivation_time(self) -> str:
        """Estimate the time for one key derivation.

        Returns a human-readable string with the estimated time.
        Useful for user feedback on why operations might be slow.

        Returns:
            Estimated time as a string (e.g., "~0.2 seconds")

        Note:
            This is a rough estimate and varies by hardware.
            200,000 iterations typically takes 0.1-0.5 seconds.
        """
        # Rough estimate: ~1ms per 1000 iterations on modern hardware
        estimated_ms = (self._iterations / 1000) * 1

        if estimated_ms < 1000:
            return f"~{estimated_ms:.0f} milliseconds"
        else:
            return f"~{estimated_ms/1000:.1f} seconds"
