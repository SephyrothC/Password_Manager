"""
Authentication service for master password verification.
"""

import logging
from typing import Optional
from datetime import datetime

from ..crypto.key_derivation import KeyDerivationService
from ..database.repository import UserRepository
from ..database.models import User

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """Exception raised for authentication failures."""
    pass


class AuthenticationService:
    """Handles user authentication and account management.

    Features:
    - Master password verification
    - Failed attempt tracking
    - Account locking after too many failures
    - Automatic unlocking after timeout
    """

    # Security settings
    MAX_FAILED_ATTEMPTS = 5
    LOCK_DURATION_MINUTES = 15

    def __init__(
        self,
        user_repo: UserRepository,
        kdf_service: KeyDerivationService
    ):
        """Initialize the authentication service.

        Args:
            user_repo: User repository for database operations
            kdf_service: Key derivation service for password hashing
        """
        self._user_repo = user_repo
        self._kdf = kdf_service
        logger.info("AuthenticationService initialized")

    def create_user(
        self,
        username: str,
        master_password: str
    ) -> User:
        """Create a new user with master password.

        Args:
            username: Unique username
            master_password: Master password (will be hashed)

        Returns:
            Created User object

        Raises:
            AuthenticationError: If username already exists
        """
        try:
            # Derive key from master password
            password_hash, salt = self._kdf.derive_key(master_password)

            # Create user in database
            user = self._user_repo.create_user(
                username=username,
                master_password_hash=password_hash,
                salt=salt
            )

            logger.info(f"User created: {username}")
            return user

        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            raise AuthenticationError(f"Failed to create user: {e}") from e

    def authenticate(
        self,
        username: str,
        master_password: str
    ) -> Optional[User]:
        """Authenticate a user with their master password.

        Args:
            username: Username
            master_password: Master password to verify

        Returns:
            User object if authentication succeeds, None otherwise

        Raises:
            AuthenticationError: If account is locked
        """
        user = self._user_repo.get_user_by_username(username)

        if not user:
            logger.warning(f"Authentication failed: User '{username}' not found")
            return None

        # Check if account is locked
        if user.is_locked():
            logger.warning(f"Authentication failed: Account '{username}' is locked")
            raise AuthenticationError(
                f"Account locked until {user.locked_until.strftime('%Y-%m-%d %H:%M:%S')}. "
                f"Too many failed attempts."
            )

        # Verify password
        if self._verify_password(user, master_password):
            # Success - reset failed attempts
            self._user_repo.reset_failed_attempts(user.id)
            logger.info(f"User '{username}' authenticated successfully")
            return user
        else:
            # Failure - increment counter and possibly lock account
            failed_count = self._user_repo.increment_failed_attempts(user.id)

            if failed_count >= self.MAX_FAILED_ATTEMPTS:
                self._user_repo.lock_user(user.id, self.LOCK_DURATION_MINUTES)
                logger.warning(
                    f"Account '{username}' locked after {failed_count} failed attempts"
                )
                raise AuthenticationError(
                    f"Account locked for {self.LOCK_DURATION_MINUTES} minutes. "
                    f"Too many failed attempts."
                )

            remaining = self.MAX_FAILED_ATTEMPTS - failed_count
            logger.warning(
                f"Failed authentication for '{username}'. "
                f"{remaining} attempts remaining."
            )

            return None

    def change_master_password(
        self,
        user_id: str,
        old_password: str,
        new_password: str
    ) -> bool:
        """Change a user's master password.

        Args:
            user_id: User ID
            old_password: Current master password (for verification)
            new_password: New master password

        Returns:
            True if successful, False if old password is incorrect

        Raises:
            AuthenticationError: If user not found
        """
        user = self._user_repo.get_user_by_id(user_id)

        if not user:
            raise AuthenticationError(f"User not found: {user_id}")

        # Verify old password
        if not self._verify_password(user, old_password):
            logger.warning(f"Password change failed: Incorrect old password")
            return False

        # Derive new password hash
        new_hash, new_salt = self._kdf.derive_key(new_password)

        # Update in database
        self._user_repo.update_user_password(user_id, new_hash, new_salt)

        logger.info(f"Master password changed for user {user_id}")
        return True

    def _verify_password(self, user: User, password: str) -> bool:
        """Verify a password against stored hash.

        Args:
            user: User object with stored hash and salt
            password: Password to verify

        Returns:
            True if password matches, False otherwise
        """
        return self._kdf.verify_password(
            password=password,
            stored_key=user.master_password_hash,
            salt=user.salt
        )

    def user_exists(self, username: str) -> bool:
        """Check if a user exists.

        Args:
            username: Username to check

        Returns:
            True if user exists, False otherwise
        """
        user = self._user_repo.get_user_by_username(username)
        return user is not None
