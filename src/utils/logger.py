"""
Logging configuration and utilities.

Provides structured logging with sensitive data filtering.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional


class SensitiveDataFilter(logging.Filter):
    """Filters sensitive data from log messages.

    Prevents passwords, keys, tokens, and other secrets from being logged.
    """

    # Patterns to detect sensitive data
    SENSITIVE_PATTERNS = [
        'password',
        'passwd',
        'pwd',
        'secret',
        'token',
        'key',
        'api_key',
        'apikey',
        'authorization',
        'auth',
    ]

    def filter(self, record: logging.LogRecord) -> bool:
        """Filter sensitive data from log records.

        Args:
            record: Log record to filter

        Returns:
            True (always allow the record, but modify it if needed)
        """
        message = record.getMessage().lower()

        # Check if message contains sensitive patterns
        for pattern in self.SENSITIVE_PATTERNS:
            if pattern in message:
                # Redact the entire message if it contains sensitive keywords
                record.msg = self._redact_message(record.msg)
                record.args = tuple()
                break

        return True

    def _redact_message(self, message: str) -> str:
        """Redact sensitive parts of a message.

        Args:
            message: Original message

        Returns:
            Redacted message
        """
        # For now, return a generic redacted message
        # In production, you might want more sophisticated redaction
        return "[REDACTED - Sensitive data]"


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[Path] = None,
    console_output: bool = True,
    filter_sensitive: bool = True
) -> None:
    """Configure application logging.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        console_output: Whether to output to console
        filter_sensitive: Whether to filter sensitive data

    Example:
        >>> setup_logging(log_level="DEBUG", log_file=Path("app.log"))
    """
    # Create logs directory if using file logging
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)

    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))

    # Remove existing handlers
    logger.handlers.clear()

    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler with rotation
    if log_file:
        file_handler = logging.handlers.RotatingFileHandler(
            filename=log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Add sensitive data filter
    if filter_sensitive:
        sensitive_filter = SensitiveDataFilter()
        logger.addFilter(sensitive_filter)

    logger.info(f"Logging initialized (level={log_level})")


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Application started")
    """
    return logging.getLogger(name)
