"""
Main Password Manager facade - combines all services.
"""

import logging
from pathlib import Path
from typing import Optional, List, Dict, Any

from ..crypto.encryption import EncryptionService
from ..crypto.key_derivation import KeyDerivationService
from ..crypto.secure_random import SecureRandomGenerator
from ..database.repository import PasswordRepository, UserRepository
from ..utils.validators import PasswordValidator
from ..utils.generators import PasswordGenerator
from .vault import Vault, VaultError
from .authentication import AuthenticationService, AuthenticationError

logger = logging.getLogger(__name__)


class PasswordManager:
    """Main password manager facade.

    This is the primary interface for the password manager application.
    It coordinates all services (auth, vault, crypto, validation, etc.)
    """

    def __init__(self, database_url: str, common_passwords_file: Optional[Path] = None):
        """Initialize the password manager.

        Args:
            database_url: SQLAlchemy database URL
            common_passwords_file: Optional path to common passwords file
        """
        # Initialize core services
        self._random_gen = SecureRandomGenerator()
        self._kdf = KeyDerivationService()
        self._encryption = EncryptionService(self._random_gen)

        # Initialize repositories
        self._user_repo = UserRepository(database_url)
        self._password_repo = PasswordRepository(database_url)

        # Create tables if they don't exist
        self._user_repo.create_tables()

        # Initialize authentication service
        self._auth = AuthenticationService(self._user_repo, self._kdf)

        # Initialize utilities
        self._validator = PasswordValidator(common_passwords_file)
        self._generator = PasswordGenerator(self._random_gen)

        # Current session
        self._current_user_id: Optional[str] = None
        self._current_vault: Optional[Vault] = None

        logger.info("PasswordManager initialized")

    # ==================== User Management ====================

    def create_user(self, username: str, master_password: str) -> bool:
        """Create a new user account.

        Args:
            username: Unique username
            master_password: Master password

        Returns:
            True if created successfully

        Raises:
            AuthenticationError: If username already exists
        """
        # Validate master password
        validation = self._validator.validate(
            master_password,
            check_hibp=False,  # Don't check HIBP for master password
            check_common=True
        )

        if not validation["is_valid"]:
            issues = ", ".join(validation["issues"])
            raise ValueError(f"Master password is not strong enough: {issues}")

        try:
            self._auth.create_user(username, master_password)
            logger.info(f"User created: {username}")
            return True
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            raise

    def login(self, username: str, master_password: str) -> bool:
        """Login with username and master password.

        Args:
            username: Username
            master_password: Master password

        Returns:
            True if login successful, False otherwise

        Raises:
            AuthenticationError: If account is locked
        """
        user = self._auth.authenticate(username, master_password)

        if user:
            self._current_user_id = user.id

            # Create and unlock vault
            self._current_vault = Vault(
                user_id=user.id,
                master_password=master_password,
                encryption_service=self._encryption,
                kdf_service=self._kdf,
                password_repo=self._password_repo
            )
            self._current_vault.unlock()

            logger.info(f"User logged in: {username}")
            return True

        return False

    def logout(self) -> None:
        """Logout and lock the vault."""
        if self._current_vault:
            self._current_vault.lock()

        self._current_user_id = None
        self._current_vault = None

        logger.info("User logged out")

    def is_logged_in(self) -> bool:
        """Check if a user is logged in.

        Returns:
            True if logged in, False otherwise
        """
        return self._current_user_id is not None and self._current_vault is not None

    def change_master_password(self, old_password: str, new_password: str) -> bool:
        """Change the master password.

        WARNING: This does NOT re-encrypt existing passwords.
        For a production system, you would need to re-encrypt all passwords.

        Args:
            old_password: Current master password
            new_password: New master password

        Returns:
            True if successful, False otherwise

        Raises:
            ValueError: If not logged in or new password is weak
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to change master password")

        # Validate new password
        validation = self._validator.validate(
            new_password,
            check_hibp=False,
            check_common=True
        )

        if not validation["is_valid"]:
            issues = ", ".join(validation["issues"])
            raise ValueError(f"New master password is not strong enough: {issues}")

        success = self._auth.change_master_password(
            self._current_user_id,
            old_password,
            new_password
        )

        if success:
            logger.info("Master password changed successfully")
            # TODO: In production, re-encrypt all passwords with new master password

        return success

    # ==================== Password Management ====================

    def add_password(
        self,
        website: str,
        username: str,
        password: Optional[str] = None,
        generate: bool = False,
        length: int = 16,
        notes: Optional[str] = None,
        category: Optional[str] = None
    ) -> str:
        """Add a new password entry.

        Args:
            website: Website URL or service name
            username: Username for the service
            password: Password (if not generating)
            generate: Whether to generate a password
            length: Length of generated password
            notes: Optional notes
            category: Optional category

        Returns:
            ID of the created entry

        Raises:
            ValueError: If not logged in or invalid parameters
            VaultError: If vault operation fails
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to add passwords")

        # Generate password if requested
        if generate:
            password = self._generator.generate(length=length)
        elif not password:
            raise ValueError("Must provide password or set generate=True")

        # Validate password
        validation = self._validator.validate(password)
        if not validation["is_valid"]:
            logger.warning(
                f"Password being stored has issues: {', '.join(validation['issues'])}"
            )

        entry_id = self._current_vault.add_password(
            website=website,
            username=username,
            password=password,
            notes=notes,
            category=category
        )

        logger.info(f"Password added for {website}")
        return entry_id

    def get_password(self, entry_id: str) -> Optional[str]:
        """Get a password by entry ID.

        Args:
            entry_id: Entry ID

        Returns:
            Decrypted password or None if not found

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to retrieve passwords")

        return self._current_vault.get_password(entry_id)

    def list_passwords(self) -> List[Dict[str, Any]]:
        """List all password entries (without actual passwords).

        Returns:
            List of entry dictionaries

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to list passwords")

        return self._current_vault.list_entries()

    def search_passwords(self, search_term: str) -> List[Dict[str, Any]]:
        """Search password entries.

        Args:
            search_term: Search term

        Returns:
            List of matching entries

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to search passwords")

        return self._current_vault.search_entries(search_term)

    def update_password(
        self,
        entry_id: str,
        new_password: Optional[str] = None,
        new_username: Optional[str] = None,
        new_website: Optional[str] = None,
        new_notes: Optional[str] = None,
        new_category: Optional[str] = None
    ) -> bool:
        """Update a password entry.

        Args:
            entry_id: Entry ID
            new_password: New password (if changing)
            new_username: New username (if changing)
            new_website: New website (if changing)
            new_notes: New notes (if changing)
            new_category: New category (if changing)

        Returns:
            True if updated, False if not found

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to update passwords")

        return self._current_vault.update_password(
            entry_id=entry_id,
            new_password=new_password,
            new_username=new_username,
            new_website=new_website,
            new_notes=new_notes,
            new_category=new_category
        )

    def delete_password(self, entry_id: str) -> bool:
        """Delete a password entry.

        Args:
            entry_id: Entry ID

        Returns:
            True if deleted, False if not found

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in to delete passwords")

        return self._current_vault.delete_entry(entry_id)

    # ==================== Password Utilities ====================

    def generate_password(self, length: int = 16, **kwargs) -> str:
        """Generate a secure random password.

        Args:
            length: Password length
            **kwargs: Additional options for generator

        Returns:
            Generated password
        """
        return self._generator.generate(length=length, **kwargs)

    def validate_password(
        self,
        password: str,
        check_hibp: bool = True
    ) -> Dict[str, Any]:
        """Validate a password's strength and security.

        Args:
            password: Password to validate
            check_hibp: Whether to check against HIBP

        Returns:
            Validation results dictionary
        """
        return self._validator.validate(password, check_hibp=check_hibp)

    def generate_passphrase(
        self,
        phrase: str,
        apply_leet: bool = True
    ) -> str:
        """Generate a password from a phrase using leet-speak.

        Args:
            phrase: Input phrase
            apply_leet: Whether to apply leet-speak transformation

        Returns:
            Transformed password
        """
        return self._generator.transform_to_leet(phrase, apply_leet=apply_leet)

    # ==================== Utility Methods ====================

    def get_categories(self) -> List[str]:
        """Get list of all categories.

        Returns:
            List of category names

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in")

        return self._current_vault.get_categories()

    def get_entry_details(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Get entry details (without password).

        Args:
            entry_id: Entry ID

        Returns:
            Entry details or None if not found

        Raises:
            ValueError: If not logged in
        """
        if not self.is_logged_in():
            raise ValueError("Must be logged in")

        return self._current_vault.get_entry(entry_id)
