"""
Cryptographically secure random number generation.

This module provides secure random generation using the OS's CSPRNG
(Cryptographically Secure Pseudo-Random Number Generator).
"""

import secrets
import string
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class SecureRandomGenerator:
    """Provides cryptographically secure random generation.

    Uses Python's `secrets` module which internally uses os.urandom(),
    sourcing randomness from the operating system's CSPRNG:
    - Linux: /dev/urandom
    - Windows: CryptGenRandom()
    - macOS: /dev/random

    Security note:
        NEVER use the standard `random` module for cryptographic purposes.
        It uses a deterministic PRNG (Mersenne Twister) which is NOT secure.
    """

    # Character sets for password generation
    LOWERCASE = string.ascii_lowercase
    UPPERCASE = string.ascii_uppercase
    DIGITS = string.digits
    SPECIAL_CHARS = string.punctuation

    def __init__(self):
        """Initialize the secure random generator."""
        logger.debug("SecureRandomGenerator initialized")

    def generate_bytes(self, length: int) -> bytes:
        """Generate cryptographically secure random bytes.

        Args:
            length: Number of bytes to generate

        Returns:
            Random bytes of specified length

        Raises:
            ValueError: If length is not positive

        Example:
            >>> rng = SecureRandomGenerator()
            >>> random_bytes = rng.generate_bytes(32)
            >>> len(random_bytes)
            32
        """
        if length <= 0:
            raise ValueError("Length must be positive")

        return secrets.token_bytes(length)

    def generate_hex(self, length: int) -> str:
        """Generate a random hexadecimal string.

        Args:
            length: Number of bytes (hex string will be 2x this length)

        Returns:
            Hexadecimal string

        Example:
            >>> rng = SecureRandomGenerator()
            >>> hex_str = rng.generate_hex(16)
            >>> len(hex_str)
            32
        """
        if length <= 0:
            raise ValueError("Length must be positive")

        return secrets.token_hex(length)

    def generate_urlsafe(self, length: int) -> str:
        """Generate a URL-safe random string.

        Args:
            length: Number of bytes (output may be slightly longer)

        Returns:
            URL-safe string (base64-encoded)

        Example:
            >>> rng = SecureRandomGenerator()
            >>> token = rng.generate_urlsafe(32)
            >>> all(c in string.ascii_letters + string.digits + '-_' for c in token)
            True
        """
        if length <= 0:
            raise ValueError("Length must be positive")

        return secrets.token_urlsafe(length)

    def generate_password(
        self,
        length: int = 16,
        use_lowercase: bool = True,
        use_uppercase: bool = True,
        use_digits: bool = True,
        use_special: bool = True,
        min_lowercase: int = 1,
        min_uppercase: int = 1,
        min_digits: int = 2,
        min_special: int = 1
    ) -> str:
        """Generate a cryptographically secure random password.

        Ensures minimum character requirements are met while maintaining
        cryptographic security.

        Args:
            length: Total password length (must be >= sum of minimums)
            use_lowercase: Include lowercase letters
            use_uppercase: Include uppercase letters
            use_digits: Include digits
            use_special: Include special characters
            min_lowercase: Minimum lowercase letters required
            min_uppercase: Minimum uppercase letters required
            min_digits: Minimum digits required
            min_special: Minimum special characters required

        Returns:
            Securely generated random password

        Raises:
            ValueError: If parameters are invalid or conflicting

        Example:
            >>> rng = SecureRandomGenerator()
            >>> password = rng.generate_password(16)
            >>> len(password)
            16
            >>> any(c.islower() for c in password)
            True
            >>> any(c.isupper() for c in password)
            True
            >>> any(c.isdigit() for c in password)
            True

        Security Note:
            The password generation algorithm:
            1. First ensures minimum requirements are met
            2. Then fills remaining positions randomly
            3. Finally shuffles all characters to prevent patterns
        """
        # Validate parameters
        total_min = (
            (min_lowercase if use_lowercase else 0) +
            (min_uppercase if use_uppercase else 0) +
            (min_digits if use_digits else 0) +
            (min_special if use_special else 0)
        )

        if length < total_min:
            raise ValueError(
                f"Password length ({length}) must be >= sum of minimums ({total_min})"
            )

        # Build character set
        charset = ""
        if use_lowercase:
            charset += self.LOWERCASE
        if use_uppercase:
            charset += self.UPPERCASE
        if use_digits:
            charset += self.DIGITS
        if use_special:
            charset += self.SPECIAL_CHARS

        if not charset:
            raise ValueError("At least one character type must be enabled")

        # Generate password with minimum requirements
        password_chars = []

        # Add minimum required characters
        if use_lowercase and min_lowercase > 0:
            password_chars.extend(
                secrets.choice(self.LOWERCASE) for _ in range(min_lowercase)
            )
        if use_uppercase and min_uppercase > 0:
            password_chars.extend(
                secrets.choice(self.UPPERCASE) for _ in range(min_uppercase)
            )
        if use_digits and min_digits > 0:
            password_chars.extend(
                secrets.choice(self.DIGITS) for _ in range(min_digits)
            )
        if use_special and min_special > 0:
            password_chars.extend(
                secrets.choice(self.SPECIAL_CHARS) for _ in range(min_special)
            )

        # Fill remaining length with random characters from full charset
        remaining = length - len(password_chars)
        password_chars.extend(
            secrets.choice(charset) for _ in range(remaining)
        )

        # Shuffle to avoid predictable patterns
        # Using secrets.SystemRandom for secure shuffling
        secure_random = secrets.SystemRandom()
        secure_random.shuffle(password_chars)

        password = ''.join(password_chars)

        logger.debug(f"Generated secure password of length {length}")

        return password

    def choice(self, sequence):
        """Choose a random element from a non-empty sequence securely.

        Args:
            sequence: Non-empty sequence to choose from

        Returns:
            Random element from the sequence

        Raises:
            ValueError: If sequence is empty

        Example:
            >>> rng = SecureRandomGenerator()
            >>> colors = ['red', 'green', 'blue']
            >>> color = rng.choice(colors)
            >>> color in colors
            True
        """
        if not sequence:
            raise ValueError("Cannot choose from empty sequence")

        return secrets.choice(sequence)

    def randbelow(self, exclusive_upper_bound: int) -> int:
        """Return a random int in the range [0, n).

        Args:
            exclusive_upper_bound: Upper bound (exclusive)

        Returns:
            Random integer in range [0, exclusive_upper_bound)

        Raises:
            ValueError: If exclusive_upper_bound is not positive

        Example:
            >>> rng = SecureRandomGenerator()
            >>> number = rng.randbelow(100)
            >>> 0 <= number < 100
            True
        """
        if exclusive_upper_bound <= 0:
            raise ValueError("Upper bound must be positive")

        return secrets.randbelow(exclusive_upper_bound)
