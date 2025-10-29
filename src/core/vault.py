"""
Secure vault for encrypted password storage.
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from ..crypto.encryption import EncryptionService, EncryptedData
from ..crypto.key_derivation import KeyDerivationService
from ..database.repository import PasswordRepository
from ..database.models import PasswordEntry

logger = logging.getLogger(__name__)


class VaultError(Exception):
    """Base exception for vault errors."""
    pass


class VaultLockedError(VaultError):
    """Exception raised when vault is locked."""
    pass


class Vault:
    """Secure vault for storing and retrieving encrypted passwords.

    The vault manages:
    - Encryption/decryption of passwords
    - Auto-lock after inactivity
    - Session management
    - CRUD operations on password entries
    """

    # Session timeout in seconds
    SESSION_TIMEOUT = 300  # 5 minutes

    def __init__(
        self,
        user_id: str,
        master_password: str,
        encryption_service: EncryptionService,
        kdf_service: KeyDerivationService,
        password_repo: PasswordRepository
    ):
        """Initialize the vault.

        Args:
            user_id: User ID who owns this vault
            master_password: Master password for key derivation
            encryption_service: Encryption service
            kdf_service: Key derivation service
            password_repo: Password repository
        """
        self._user_id = user_id
        self._master_password = master_password
        self._encryption = encryption_service
        self._kdf = kdf_service
        self._repo = password_repo

        # Session state
        self._is_locked = True
        self._last_activity: Optional[datetime] = None
        self._master_key: Optional[bytes] = None

        logger.info(f"Vault initialized for user {user_id}")

    def unlock(self) -> None:
        """Unlock the vault.

        Derives the master encryption key from the master password.
        """
        if not self._is_locked:
            logger.debug("Vault already unlocked")
            return

        # Derive master key (we don't need the salt here as it's stored per-entry)
        # This master key will be used with per-entry salts
        self._master_key, _ = self._kdf.derive_key(self._master_password)

        self._is_locked = False
        self._last_activity = datetime.utcnow()

        logger.info("Vault unlocked")

    def lock(self) -> None:
        """Lock the vault and clear sensitive data from memory."""
        self._is_locked = True
        self._master_key = None
        self._last_activity = None

        logger.info("Vault locked")

    def is_locked(self) -> bool:
        """Check if vault is locked.

        Returns:
            True if locked, False otherwise
        """
        # Auto-lock if session timeout exceeded
        if not self._is_locked and self._last_activity:
            elapsed = (datetime.utcnow() - self._last_activity).total_seconds()
            if elapsed > self.SESSION_TIMEOUT:
                logger.info("Vault auto-locked due to inactivity")
                self.lock()

        return self._is_locked

    def _ensure_unlocked(self) -> None:
        """Ensure vault is unlocked before operation.

        Raises:
            VaultLockedError: If vault is locked
        """
        if self.is_locked():
            raise VaultLockedError("Vault is locked. Please unlock first.")

        # Update last activity
        self._last_activity = datetime.utcnow()

    def add_password(
        self,
        website: str,
        username: str,
        password: str,
        notes: Optional[str] = None,
        category: Optional[str] = None
    ) -> str:
        """Add a new password to the vault.

        Args:
            website: Website URL or service name
            username: Username for the service
            password: Password in plaintext (will be encrypted)
            notes: Optional notes (will be encrypted)
            category: Optional category

        Returns:
            ID of the created entry

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        # Derive encryption key for this entry with unique salt
        encryption_key, salt = self._kdf.derive_key(self._master_password)

        # Encrypt password
        encrypted = self._encryption.encrypt(password, encryption_key)

        # Encrypt notes if provided
        encrypted_notes = None
        if notes:
            encrypted_notes_data = self._encryption.encrypt(notes, encryption_key)
            encrypted_notes = encrypted_notes_data.to_bytes()

        # Store in database
        entry = self._repo.create_entry(
            user_id=self._user_id,
            website=website,
            username=username,
            encrypted_password=encrypted.ciphertext,
            salt=salt,
            nonce=encrypted.nonce,
            tag=encrypted.tag,
            encrypted_notes=encrypted_notes,
            category=category
        )

        logger.info(f"Password added for {website}")
        return entry.id

    def get_password(self, entry_id: str) -> Optional[str]:
        """Retrieve and decrypt a password.

        Args:
            entry_id: Entry ID

        Returns:
            Decrypted password or None if not found

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entry = self._repo.get_entry_by_id(entry_id)
        if not entry:
            return None

        # Verify entry belongs to this user
        if entry.user_id != self._user_id:
            logger.warning(f"Unauthorized access attempt to entry {entry_id}")
            return None

        # Derive decryption key using stored salt
        decryption_key, _ = self._kdf.derive_key(
            self._master_password,
            salt=entry.salt
        )

        # Decrypt password
        encrypted = EncryptedData(
            ciphertext=entry.encrypted_password,
            nonce=entry.nonce,
            tag=entry.tag,
            salt=entry.salt
        )

        try:
            password_bytes = self._encryption.decrypt(encrypted, decryption_key)
            password = password_bytes.decode('utf-8')

            # Mark as accessed
            self._repo.mark_entry_accessed(entry_id)

            logger.debug(f"Password retrieved for entry {entry_id}")
            return password

        except Exception as e:
            logger.error(f"Failed to decrypt password: {e}")
            raise VaultError(f"Failed to decrypt password: {e}") from e

    def get_entry(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Get full entry information (without decrypting password).

        Args:
            entry_id: Entry ID

        Returns:
            Dictionary with entry information or None if not found

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entry = self._repo.get_entry_by_id(entry_id)
        if not entry or entry.user_id != self._user_id:
            return None

        return {
            "id": entry.id,
            "website": entry.website,
            "username": entry.username,
            "category": entry.category,
            "created_at": entry.created_at.isoformat(),
            "modified_at": entry.modified_at.isoformat(),
            "last_accessed": entry.last_accessed.isoformat() if entry.last_accessed else None
        }

    def list_entries(self) -> List[Dict[str, Any]]:
        """List all password entries (without passwords).

        Returns:
            List of entry dictionaries

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entries = self._repo.get_entries_by_user(self._user_id)

        return [
            {
                "id": entry.id,
                "website": entry.website,
                "username": entry.username,
                "category": entry.category,
                "created_at": entry.created_at.isoformat(),
                "last_accessed": entry.last_accessed.isoformat() if entry.last_accessed else None
            }
            for entry in entries
        ]

    def search_entries(self, search_term: str) -> List[Dict[str, Any]]:
        """Search entries by website or username.

        Args:
            search_term: Search term

        Returns:
            List of matching entry dictionaries

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entries = self._repo.search_entries(self._user_id, search_term)

        return [
            {
                "id": entry.id,
                "website": entry.website,
                "username": entry.username,
                "category": entry.category,
                "created_at": entry.created_at.isoformat()
            }
            for entry in entries
        ]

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
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entry = self._repo.get_entry_by_id(entry_id)
        if not entry or entry.user_id != self._user_id:
            return False

        update_data = {}

        # Update password if provided
        if new_password is not None:
            # Generate new salt and encrypt with new key
            encryption_key, salt = self._kdf.derive_key(self._master_password)
            encrypted = self._encryption.encrypt(new_password, encryption_key)

            update_data.update({
                "encrypted_password": encrypted.ciphertext,
                "salt": salt,
                "nonce": encrypted.nonce,
                "tag": encrypted.tag
            })

        # Update notes if provided
        if new_notes is not None:
            encryption_key, _ = self._kdf.derive_key(
                self._master_password,
                salt=entry.salt
            )
            encrypted_notes_data = self._encryption.encrypt(new_notes, encryption_key)
            update_data["encrypted_notes"] = encrypted_notes_data.to_bytes()

        # Update other fields
        if new_username is not None:
            update_data["username"] = new_username
        if new_website is not None:
            update_data["website"] = new_website
        if new_category is not None:
            update_data["category"] = new_category

        self._repo.update_entry(entry_id, **update_data)

        logger.info(f"Entry {entry_id} updated")
        return True

    def delete_entry(self, entry_id: str) -> bool:
        """Delete a password entry.

        Args:
            entry_id: Entry ID

        Returns:
            True if deleted, False if not found

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        # Verify ownership before deleting
        entry = self._repo.get_entry_by_id(entry_id)
        if not entry or entry.user_id != self._user_id:
            return False

        success = self._repo.delete_entry(entry_id)

        if success:
            logger.info(f"Entry {entry_id} deleted")

        return success

    def get_categories(self) -> List[str]:
        """Get list of all categories used.

        Returns:
            List of unique category names

        Raises:
            VaultLockedError: If vault is locked
        """
        self._ensure_unlocked()

        entries = self._repo.get_entries_by_user(self._user_id)
        categories = {entry.category for entry in entries if entry.category}

        return sorted(categories)
