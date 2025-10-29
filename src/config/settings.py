"""
Application settings and configuration.
"""

import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class Settings:
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "sqlite:///passwords.db"

    # Security
    session_timeout: int = 300  # seconds
    max_login_attempts: int = 5
    lock_duration: int = 900  # seconds

    # Encryption
    kdf_iterations: int = 200_000
    salt_length: int = 32

    # Logging
    log_level: str = "INFO"
    log_file: Optional[Path] = Path("logs/password_manager.log")

    # Data files
    common_passwords_file: Optional[Path] = Path("data/data.csv")

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from environment variables.

        Returns:
            Settings instance with values from environment
        """
        return cls(
            database_url=os.getenv("DATABASE_URL", "sqlite:///passwords.db"),
            session_timeout=int(os.getenv("SESSION_TIMEOUT", "300")),
            max_login_attempts=int(os.getenv("MAX_LOGIN_ATTEMPTS", "5")),
            lock_duration=int(os.getenv("LOCK_DURATION", "900")),
            kdf_iterations=int(os.getenv("KDF_ITERATIONS", "200000")),
            salt_length=int(os.getenv("SALT_LENGTH", "32")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=Path(os.getenv("LOG_FILE", "logs/password_manager.log")),
            common_passwords_file=_get_path_or_none("COMMON_PASSWORDS_FILE", "data/data.csv")
        )


def _get_path_or_none(env_var: str, default: str) -> Optional[Path]:
    """Helper to get a Path from environment or None if not exists.

    Args:
        env_var: Environment variable name
        default: Default path string

    Returns:
        Path object or None
    """
    path_str = os.getenv(env_var, default)
    path = Path(path_str)

    return path if path.exists() else None


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get the global settings instance.

    Returns:
        Settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings.from_env()
    return _settings
