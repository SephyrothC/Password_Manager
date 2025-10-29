"""
Password and passphrase generation utilities.

Includes secure random password generation and leet-speak passphrase
transformation.
"""

import logging
from typing import Optional

from ..crypto.secure_random import SecureRandomGenerator

logger = logging.getLogger(__name__)


class PasswordGenerator:
    """Generates secure random passwords and passphrases.

    Features:
    - Cryptographically secure random generation
    - Customizable character sets
    - Leet-speak passphrase transformation
    - Configurable minimum requirements
    """

    # Leet speak character mapping
    LEET_SPEAK_MAP = {
        'a': '@',
        'e': '3',
        'i': '!',
        'o': '0',
        's': '5',
        'l': '|',
        'b': '8',
        't': '7',
        'g': '9',
    }

    def __init__(self, random_generator: Optional[SecureRandomGenerator] = None):
        """Initialize the password generator.

        Args:
            random_generator: Custom random generator (uses default if None)
        """
        self._random = random_generator or SecureRandomGenerator()
        logger.debug("PasswordGenerator initialized")

    def generate(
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
        """Generate a secure random password.

        Args:
            length: Password length (minimum 8, recommended 16+)
            use_lowercase: Include lowercase letters
            use_uppercase: Include uppercase letters
            use_digits: Include digits
            use_special: Include special characters
            min_lowercase: Minimum lowercase letters
            min_uppercase: Minimum uppercase letters
            min_digits: Minimum digits
            min_special: Minimum special characters

        Returns:
            Securely generated password

        Raises:
            ValueError: If parameters are invalid

        Example:
            >>> gen = PasswordGenerator()
            >>> password = gen.generate(16)
            >>> len(password)
            16
            >>> password.isalnum()  # Should be False (contains special chars)
            False
        """
        if length < 8:
            raise ValueError("Password length must be at least 8")

        password = self._random.generate_password(
            length=length,
            use_lowercase=use_lowercase,
            use_uppercase=use_uppercase,
            use_digits=use_digits,
            use_special=use_special,
            min_lowercase=min_lowercase,
            min_uppercase=min_uppercase,
            min_digits=min_digits,
            min_special=min_special
        )

        logger.debug(f"Generated password of length {length}")
        return password

    def generate_memorable(
        self,
        word_count: int = 4,
        separator: str = '-',
        capitalize: bool = True,
        add_numbers: bool = True
    ) -> str:
        """Generate a memorable passphrase using random words.

        Note: This is a simplified version. For production, consider using
        a word list like EFF's diceware list.

        Args:
            word_count: Number of words
            separator: Character to separate words
            capitalize: Capitalize first letter of each word
            add_numbers: Add random numbers at the end

        Returns:
            Memorable passphrase

        Example:
            >>> gen = PasswordGenerator()
            >>> passphrase = gen.generate_memorable(3)
            >>> '-' in passphrase
            True
        """
        # Simple word list (in production, use a larger curated list)
        simple_words = [
            'apple', 'banana', 'cherry', 'dragon', 'elephant', 'falcon',
            'guitar', 'hammer', 'island', 'jungle', 'kitchen', 'lion',
            'mountain', 'notebook', 'ocean', 'piano', 'queen', 'river',
            'sunset', 'tiger', 'umbrella', 'volcano', 'window', 'xylophone',
            'yellow', 'zebra', 'garden', 'forest', 'castle', 'bridge'
        ]

        words = []
        for _ in range(word_count):
            word = self._random.choice(simple_words)
            if capitalize:
                word = word.capitalize()
            words.append(word)

        passphrase = separator.join(words)

        if add_numbers:
            numbers = ''.join(str(self._random.randbelow(10)) for _ in range(3))
            passphrase += separator + numbers

        logger.debug(f"Generated memorable passphrase with {word_count} words")
        return passphrase

    def transform_to_leet(
        self,
        phrase: str,
        capitalize_words: bool = True,
        apply_leet: bool = True
    ) -> str:
        """Transform a phrase into a leet-speak password.

        Args:
            phrase: Input phrase
            capitalize_words: Capitalize first letter of each word
            apply_leet: Apply leet-speak character substitution

        Returns:
            Transformed password

        Example:
            >>> gen = PasswordGenerator()
            >>> result = gen.transform_to_leet("hello world")
            >>> 'H' in result  # First letter capitalized
            True
            >>> '3' in result  # 'e' -> '3'
            True
        """
        if not phrase:
            raise ValueError("Phrase cannot be empty")

        result = []
        should_capitalize = True

        for char in phrase:
            # Handle spaces
            if char == ' ':
                should_capitalize = True
                continue

            # Capitalize first letter of each word
            if capitalize_words and should_capitalize and char.isalpha():
                result.append(char.upper())
                should_capitalize = False
                continue

            # Apply leet speak transformation
            if apply_leet and char.lower() in self.LEET_SPEAK_MAP:
                result.append(self.LEET_SPEAK_MAP[char.lower()])
            else:
                result.append(char)

            if char.isalpha():
                should_capitalize = False

        transformed = ''.join(result)
        logger.debug(f"Transformed phrase to leet-speak: {len(transformed)} chars")

        return transformed

    def generate_pin(self, length: int = 6) -> str:
        """Generate a random numeric PIN.

        Args:
            length: PIN length (4-12 recommended)

        Returns:
            Numeric PIN string

        Raises:
            ValueError: If length is invalid

        Example:
            >>> gen = PasswordGenerator()
            >>> pin = gen.generate_pin(6)
            >>> len(pin)
            6
            >>> pin.isdigit()
            True
        """
        if length < 4 or length > 12:
            raise ValueError("PIN length must be between 4 and 12")

        pin = ''.join(str(self._random.randbelow(10)) for _ in range(length))

        logger.debug(f"Generated PIN of length {length}")
        return pin

    def assess_strength(self, password: str) -> str:
        """Quick assessment of password strength.

        Args:
            password: Password to assess

        Returns:
            Strength rating: "Weak", "Fair", "Good", "Strong", "Very Strong"

        Example:
            >>> gen = PasswordGenerator()
            >>> gen.assess_strength("123456")
            'Weak'
            >>> gen.assess_strength("MyP@ssw0rd!2024")
            'Strong'
        """
        if len(password) < 8:
            return "Weak"

        # Count character types
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(not c.isalnum() for c in password)

        char_types = sum([has_lower, has_upper, has_digit, has_special])

        # Assess based on length and complexity
        if len(password) >= 16 and char_types >= 4:
            return "Very Strong"
        elif len(password) >= 12 and char_types >= 3:
            return "Strong"
        elif len(password) >= 10 and char_types >= 2:
            return "Good"
        elif len(password) >= 8 and char_types >= 2:
            return "Fair"
        else:
            return "Weak"
