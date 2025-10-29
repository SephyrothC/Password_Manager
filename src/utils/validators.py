"""
Validators for passwords, URLs, and other user inputs.

Includes entropy calculation, breach detection via HIBP API, and
common password database checking.
"""

import math
import string
import hashlib
import logging
import re
from typing import Optional, Dict, Any
from pathlib import Path
from urllib.parse import urlparse

import requests

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Base exception for validation errors."""
    pass


class PasswordValidator:
    """Validates password strength and security.

    Features:
    - Shannon entropy calculation
    - Common password database checking
    - Have I Been Pwned (HIBP) API integration
    - Character composition analysis
    """

    # Minimum entropy threshold (bits)
    MIN_ENTROPY = 50.0

    # Minimum password length
    MIN_LENGTH = 8

    # HIBP API endpoint
    HIBP_API_URL = "https://api.pwnedpasswords.com/range/"

    def __init__(self, common_passwords_file: Optional[Path] = None):
        """Initialize the password validator.

        Args:
            common_passwords_file: Path to common passwords CSV file
        """
        self._common_passwords: set[str] = set()

        if common_passwords_file and common_passwords_file.exists():
            self._load_common_passwords(common_passwords_file)

    def _load_common_passwords(self, file_path: Path) -> None:
        """Load common passwords from CSV file.

        Args:
            file_path: Path to the CSV file containing common passwords
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self._common_passwords = {
                    line.strip() for line in f if line.strip()
                }
            logger.info(f"Loaded {len(self._common_passwords)} common passwords")
        except Exception as e:
            logger.warning(f"Failed to load common passwords: {e}")

    def validate(
        self,
        password: str,
        check_hibp: bool = True,
        check_common: bool = True
    ) -> Dict[str, Any]:
        """Perform comprehensive password validation.

        Args:
            password: Password to validate
            check_hibp: Whether to check against HIBP database
            check_common: Whether to check against common passwords

        Returns:
            Dictionary with validation results:
            {
                "is_valid": bool,
                "entropy": float,
                "score": int (0-100),
                "issues": List[str],
                "warnings": List[str],
                "passed_checks": List[str]
            }

        Example:
            >>> validator = PasswordValidator()
            >>> result = validator.validate("MyP@ssw0rd123!")
            >>> result["is_valid"]
            False
            >>> "common_password" in result["issues"]
            True
        """
        issues = []
        warnings = []
        passed_checks = []

        # Basic length check
        if len(password) < self.MIN_LENGTH:
            issues.append(f"Password must be at least {self.MIN_LENGTH} characters")
        else:
            passed_checks.append("length_requirement")

        # Calculate entropy
        entropy = self.calculate_entropy(password)
        if entropy < self.MIN_ENTROPY:
            issues.append(
                f"Entropy too low ({entropy:.1f} bits). "
                f"Minimum {self.MIN_ENTROPY} bits required."
            )
        else:
            passed_checks.append("entropy_requirement")

        # Check common passwords
        if check_common and self._common_passwords:
            if password in self._common_passwords:
                issues.append("Password is in the common passwords list")
            else:
                passed_checks.append("not_common_password")

        # Check HIBP
        if check_hibp:
            try:
                pwned_count = self.check_hibp(password)
                if pwned_count > 0:
                    issues.append(
                        f"Password found in {pwned_count:,} data breaches (HIBP)"
                    )
                else:
                    passed_checks.append("not_breached")
            except Exception as e:
                warnings.append(f"Could not check HIBP: {e}")

        # Check character composition
        composition = self._analyze_composition(password)
        if not composition["has_uppercase"]:
            warnings.append("No uppercase letters")
        if not composition["has_lowercase"]:
            warnings.append("No lowercase letters")
        if not composition["has_digits"]:
            warnings.append("No digits")
        if not composition["has_special"]:
            warnings.append("No special characters")

        # Calculate overall score
        score = self._calculate_score(entropy, composition, len(issues))

        return {
            "is_valid": len(issues) == 0,
            "entropy": entropy,
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "passed_checks": passed_checks,
            "composition": composition
        }

    def calculate_entropy(self, password: str) -> float:
        """Calculate Shannon entropy of a password.

        Entropy = L × log₂(R)
        Where:
            L = Password length
            R = Size of character set used

        Args:
            password: Password to analyze

        Returns:
            Entropy in bits

        Example:
            >>> validator = PasswordValidator()
            >>> entropy = validator.calculate_entropy("password123")
            >>> entropy > 40
            True
        """
        if not password:
            return 0.0

        # Determine character set size
        charset_size = 0

        if any(c in string.ascii_lowercase for c in password):
            charset_size += 26
        if any(c in string.ascii_uppercase for c in password):
            charset_size += 26
        if any(c in string.digits for c in password):
            charset_size += 10
        if any(c in string.punctuation for c in password):
            charset_size += 32

        # Handle edge case
        if charset_size == 0:
            return 0.0

        # Calculate entropy
        entropy = len(password) * math.log2(charset_size)

        return entropy

    def check_hibp(self, password: str, timeout: int = 5) -> int:
        """Check if password has been compromised using HIBP API.

        Uses k-Anonymity model: only sends first 5 characters of SHA-1 hash.

        Args:
            password: Password to check
            timeout: Request timeout in seconds

        Returns:
            Number of times password appears in breaches (0 if not found)

        Raises:
            requests.RequestException: If API request fails

        Example:
            >>> validator = PasswordValidator()
            >>> count = validator.check_hibp("password123")
            >>> count > 0
            True
        """
        # Hash password with SHA-1
        sha1_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()

        # Send only first 5 characters (k-Anonymity)
        prefix = sha1_hash[:5]
        suffix = sha1_hash[5:]

        # Query HIBP API
        try:
            response = requests.get(
                f"{self.HIBP_API_URL}{prefix}",
                timeout=timeout
            )
            response.raise_for_status()

            # Parse response
            hashes = [line.split(':') for line in response.text.splitlines()]

            # Check if our hash suffix is in the results
            for hash_suffix, count in hashes:
                if hash_suffix == suffix:
                    return int(count)

            return 0

        except requests.RequestException as e:
            logger.error(f"HIBP API request failed: {e}")
            raise

    def _analyze_composition(self, password: str) -> Dict[str, bool]:
        """Analyze character composition of password.

        Args:
            password: Password to analyze

        Returns:
            Dictionary with composition flags
        """
        return {
            "has_lowercase": any(c in string.ascii_lowercase for c in password),
            "has_uppercase": any(c in string.ascii_uppercase for c in password),
            "has_digits": any(c in string.digits for c in password),
            "has_special": any(c in string.punctuation for c in password),
            "length": len(password)
        }

    def _calculate_score(
        self,
        entropy: float,
        composition: Dict[str, bool],
        issue_count: int
    ) -> int:
        """Calculate overall password strength score (0-100).

        Args:
            entropy: Entropy value
            composition: Character composition dict
            issue_count: Number of validation issues

        Returns:
            Score from 0 (weakest) to 100 (strongest)
        """
        score = 0

        # Entropy contribution (up to 60 points)
        score += min(60, (entropy / 100) * 60)

        # Composition contribution (up to 40 points, 10 each)
        if composition["has_lowercase"]:
            score += 10
        if composition["has_uppercase"]:
            score += 10
        if composition["has_digits"]:
            score += 10
        if composition["has_special"]:
            score += 10

        # Penalize for issues (20 points per issue)
        score -= issue_count * 20

        return max(0, min(100, int(score)))


class URLValidator:
    """Validates and normalizes URLs."""

    @staticmethod
    def validate(url: str) -> bool:
        """Check if a URL is valid.

        Args:
            url: URL string to validate

        Returns:
            True if valid, False otherwise

        Example:
            >>> URLValidator.validate("https://example.com")
            True
            >>> URLValidator.validate("not-a-url")
            False
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    @staticmethod
    def normalize(url: str) -> str:
        """Normalize a URL (add https:// if missing scheme).

        Args:
            url: URL to normalize

        Returns:
            Normalized URL

        Example:
            >>> URLValidator.normalize("example.com")
            'https://example.com'
            >>> URLValidator.normalize("http://example.com")
            'http://example.com'
        """
        if not url:
            return url

        # Add scheme if missing
        if not url.startswith(('http://', 'https://')):
            url = f'https://{url}'

        return url

    @staticmethod
    def extract_domain(url: str) -> Optional[str]:
        """Extract domain from URL.

        Args:
            url: URL to extract domain from

        Returns:
            Domain string or None if invalid

        Example:
            >>> URLValidator.extract_domain("https://www.example.com/path")
            'www.example.com'
        """
        try:
            parsed = urlparse(url)
            return parsed.netloc or None
        except Exception:
            return None
