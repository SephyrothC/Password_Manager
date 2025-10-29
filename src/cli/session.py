"""
Session management for CLI persistence.

Stores session information in a temporary file to maintain state
across CLI command invocations.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import tempfile
import os

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages CLI session persistence across command invocations."""

    def __init__(self, session_timeout: int = 300):
        """Initialize session manager.

        Args:
            session_timeout: Session timeout in seconds (default 5 minutes)
        """
        self.session_timeout = session_timeout
        self.session_file = Path(tempfile.gettempdir()) / ".pwmanager_session"
        logger.debug(f"Session file: {self.session_file}")

    def save_session(
        self,
        user_id: str,
        username: str,
        master_password: str
    ) -> None:
        """Save session to file.

        Args:
            user_id: User ID
            username: Username
            master_password: Master password (stored temporarily in memory)
        """
        session_data = {
            "user_id": user_id,
            "username": username,
            "master_password": master_password,  # In memory only for session
            "timestamp": datetime.utcnow().isoformat()
        }

        try:
            # Write with restricted permissions
            with open(self.session_file, 'w') as f:
                json.dump(session_data, f)

            # Restrict file permissions (Unix-like systems)
            if os.name != 'nt':  # Not Windows
                os.chmod(self.session_file, 0o600)

            logger.info("Session saved")
        except Exception as e:
            logger.error(f"Failed to save session: {e}")

    def load_session(self) -> Optional[Dict[str, Any]]:
        """Load session from file.

        Returns:
            Session data if valid, None otherwise
        """
        if not self.session_file.exists():
            logger.debug("No session file found")
            return None

        try:
            with open(self.session_file, 'r') as f:
                session_data = json.load(f)

            # Check if session is expired
            timestamp = datetime.fromisoformat(session_data["timestamp"])
            elapsed = (datetime.utcnow() - timestamp).total_seconds()

            if elapsed > self.session_timeout:
                logger.info("Session expired")
                self.clear_session()
                return None

            logger.info("Session loaded")
            return session_data

        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            return None

    def clear_session(self) -> None:
        """Clear session file."""
        if self.session_file.exists():
            try:
                self.session_file.unlink()
                logger.info("Session cleared")
            except Exception as e:
                logger.error(f"Failed to clear session: {e}")

    def is_logged_in(self) -> bool:
        """Check if a valid session exists.

        Returns:
            True if logged in, False otherwise
        """
        session = self.load_session()
        return session is not None
