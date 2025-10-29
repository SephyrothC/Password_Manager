"""
SQLAlchemy database models for users and password entries.
"""

import uuid
from datetime import datetime
from typing import List

from sqlalchemy import Column, String, LargeBinary, DateTime, Integer, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model for master password authentication.

    Stores the user's master password hash (derived with PBKDF2) and salt.
    Each user can have multiple password entries.

    Attributes:
        id: Unique identifier (UUID)
        username: Unique username for the vault
        master_password_hash: PBKDF2-derived hash of master password
        salt: Salt used for key derivation
        failed_attempts: Counter for failed authentication attempts
        locked_until: Timestamp until which the account is locked (after too many failures)
        created_at: Account creation timestamp
        modified_at: Last modification timestamp
        passwords: Relationship to PasswordEntry objects
    """

    __tablename__ = 'users'

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(255), unique=True, nullable=False, index=True)
    master_password_hash = Column(LargeBinary, nullable=False)
    salt = Column(LargeBinary, nullable=False)
    failed_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationship to password entries
    passwords = relationship(
        "PasswordEntry",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User(id='{self.id}', username='{self.username}')>"

    def is_locked(self) -> bool:
        """Check if the account is currently locked.

        Returns:
            True if locked, False otherwise
        """
        if self.locked_until is None:
            return False
        return datetime.utcnow() < self.locked_until

    def unlock(self) -> None:
        """Unlock the account and reset failed attempts."""
        self.locked_until = None
        self.failed_attempts = 0


class PasswordEntry(Base):
    """Model for individual password entries in the vault.

    Each entry stores an encrypted password along with metadata.
    The encryption uses AES-256-GCM with a unique salt and nonce per entry.

    Attributes:
        id: Unique identifier (UUID)
        user_id: Foreign key to User
        website: Website URL or service name
        username: Username/email for the service
        encrypted_password: AES-256-GCM encrypted password
        salt: Salt used for key derivation for this entry
        nonce: Nonce/IV used for AES-GCM encryption
        tag: GCM authentication tag
        encrypted_notes: Optional encrypted notes
        category: Optional category (e.g., "work", "personal", "banking")
        created_at: Entry creation timestamp
        modified_at: Last modification timestamp
        last_accessed: Last time the password was retrieved
        user: Relationship to User object
    """

    __tablename__ = 'passwords'

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)

    # Entry metadata
    website = Column(String(500), nullable=False, index=True)
    username = Column(String(255), nullable=False)
    category = Column(String(50), nullable=True, index=True)

    # Encrypted data
    encrypted_password = Column(LargeBinary, nullable=False)
    salt = Column(LargeBinary, nullable=False)
    nonce = Column(LargeBinary, nullable=False)
    tag = Column(LargeBinary, nullable=False)
    encrypted_notes = Column(LargeBinary, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_accessed = Column(DateTime, nullable=True)

    # Relationship to user
    user = relationship("User", back_populates="passwords")

    def __repr__(self) -> str:
        return f"<PasswordEntry(id='{self.id}', website='{self.website}', username='{self.username}')>"

    def mark_accessed(self) -> None:
        """Update the last_accessed timestamp."""
        self.last_accessed = datetime.utcnow()
