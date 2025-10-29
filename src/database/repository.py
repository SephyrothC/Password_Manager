"""
Repository pattern for database operations.

Provides an abstraction layer over SQLAlchemy operations.
"""

import logging
from typing import List, Optional
from datetime import datetime, timedelta

from sqlalchemy import create_engine, or_
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError

from .models import Base, User, PasswordEntry

logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """Base exception for database errors."""
    pass


class Repository:
    """Base repository with common database operations."""

    def __init__(self, database_url: str):
        """Initialize the repository with database connection.

        Args:
            database_url: SQLAlchemy database URL
                         e.g., 'sqlite:///passwords.db'
                         or 'postgresql://user:pass@localhost/dbname'
        """
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        logger.info(f"Database repository initialized: {database_url}")

    def create_tables(self) -> None:
        """Create all tables in the database."""
        Base.metadata.create_all(self.engine)
        logger.info("Database tables created")

    def drop_tables(self) -> None:
        """Drop all tables from the database.

        WARNING: This will delete all data!
        """
        Base.metadata.drop_all(self.engine)
        logger.warning("Database tables dropped")

    def get_session(self) -> Session:
        """Get a new database session.

        Returns:
            SQLAlchemy session

        Example:
            >>> repo = Repository("sqlite:///test.db")
            >>> session = repo.get_session()
            >>> # Use session...
            >>> session.close()
        """
        return self.SessionLocal()


class UserRepository(Repository):
    """Repository for User operations."""

    def create_user(
        self,
        username: str,
        master_password_hash: bytes,
        salt: bytes
    ) -> User:
        """Create a new user.

        Args:
            username: Unique username
            master_password_hash: Hashed master password
            salt: Salt used for hashing

        Returns:
            Created User object

        Raises:
            DatabaseError: If username already exists
        """
        session = self.get_session()
        try:
            user = User(
                username=username,
                master_password_hash=master_password_hash,
                salt=salt
            )
            session.add(user)
            session.commit()
            session.refresh(user)

            logger.info(f"User created: {username}")
            return user

        except IntegrityError:
            session.rollback()
            raise DatabaseError(f"Username '{username}' already exists")
        finally:
            session.close()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username.

        Args:
            username: Username to search for

        Returns:
            User object if found, None otherwise
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.username == username).first()
            return user
        finally:
            session.close()

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID.

        Args:
            user_id: User ID to search for

        Returns:
            User object if found, None otherwise
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            return user
        finally:
            session.close()

    def update_user_password(
        self,
        user_id: str,
        new_password_hash: bytes,
        new_salt: bytes
    ) -> None:
        """Update user's master password.

        Args:
            user_id: User ID
            new_password_hash: New password hash
            new_salt: New salt
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                user.master_password_hash = new_password_hash
                user.salt = new_salt
                user.modified_at = datetime.utcnow()
                session.commit()
                logger.info(f"Updated master password for user {user_id}")
        finally:
            session.close()

    def increment_failed_attempts(self, user_id: str) -> int:
        """Increment failed login attempts counter.

        Args:
            user_id: User ID

        Returns:
            New failed attempts count
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                user.failed_attempts += 1
                session.commit()
                logger.warning(f"Failed attempt #{user.failed_attempts} for user {user_id}")
                return user.failed_attempts
            return 0
        finally:
            session.close()

    def lock_user(self, user_id: str, duration_minutes: int = 15) -> None:
        """Lock a user account for a specified duration.

        Args:
            user_id: User ID
            duration_minutes: Lock duration in minutes
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                user.locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
                session.commit()
                logger.warning(f"User {user_id} locked for {duration_minutes} minutes")
        finally:
            session.close()

    def reset_failed_attempts(self, user_id: str) -> None:
        """Reset failed login attempts counter.

        Args:
            user_id: User ID
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                user.failed_attempts = 0
                user.locked_until = None
                session.commit()
                logger.info(f"Reset failed attempts for user {user_id}")
        finally:
            session.close()


class PasswordRepository(Repository):
    """Repository for PasswordEntry operations."""

    def create_entry(
        self,
        user_id: str,
        website: str,
        username: str,
        encrypted_password: bytes,
        salt: bytes,
        nonce: bytes,
        tag: bytes,
        encrypted_notes: Optional[bytes] = None,
        category: Optional[str] = None
    ) -> PasswordEntry:
        """Create a new password entry.

        Args:
            user_id: User ID
            website: Website URL or service name
            username: Username for the service
            encrypted_password: Encrypted password
            salt: Salt for key derivation
            nonce: Nonce for AES-GCM
            tag: GCM authentication tag
            encrypted_notes: Optional encrypted notes
            category: Optional category

        Returns:
            Created PasswordEntry object
        """
        session = self.get_session()
        try:
            entry = PasswordEntry(
                user_id=user_id,
                website=website,
                username=username,
                encrypted_password=encrypted_password,
                salt=salt,
                nonce=nonce,
                tag=tag,
                encrypted_notes=encrypted_notes,
                category=category
            )
            session.add(entry)
            session.commit()
            session.refresh(entry)

            logger.info(f"Created password entry for {website}")
            return entry

        finally:
            session.close()

    def get_entry_by_id(self, entry_id: str) -> Optional[PasswordEntry]:
        """Get a password entry by ID.

        Args:
            entry_id: Entry ID

        Returns:
            PasswordEntry object if found, None otherwise
        """
        session = self.get_session()
        try:
            entry = session.query(PasswordEntry).filter(
                PasswordEntry.id == entry_id
            ).first()
            return entry
        finally:
            session.close()

    def get_entries_by_user(self, user_id: str) -> List[PasswordEntry]:
        """Get all password entries for a user.

        Args:
            user_id: User ID

        Returns:
            List of PasswordEntry objects
        """
        session = self.get_session()
        try:
            entries = session.query(PasswordEntry).filter(
                PasswordEntry.user_id == user_id
            ).order_by(PasswordEntry.website).all()
            return entries
        finally:
            session.close()

    def search_entries(
        self,
        user_id: str,
        search_term: str
    ) -> List[PasswordEntry]:
        """Search password entries by website or username.

        Args:
            user_id: User ID
            search_term: Search term

        Returns:
            List of matching PasswordEntry objects
        """
        session = self.get_session()
        try:
            entries = session.query(PasswordEntry).filter(
                PasswordEntry.user_id == user_id,
                or_(
                    PasswordEntry.website.contains(search_term),
                    PasswordEntry.username.contains(search_term)
                )
            ).order_by(PasswordEntry.website).all()
            return entries
        finally:
            session.close()

    def get_entries_by_category(
        self,
        user_id: str,
        category: str
    ) -> List[PasswordEntry]:
        """Get entries by category.

        Args:
            user_id: User ID
            category: Category name

        Returns:
            List of PasswordEntry objects
        """
        session = self.get_session()
        try:
            entries = session.query(PasswordEntry).filter(
                PasswordEntry.user_id == user_id,
                PasswordEntry.category == category
            ).order_by(PasswordEntry.website).all()
            return entries
        finally:
            session.close()

    def update_entry(
        self,
        entry_id: str,
        **kwargs
    ) -> Optional[PasswordEntry]:
        """Update a password entry.

        Args:
            entry_id: Entry ID
            **kwargs: Fields to update

        Returns:
            Updated PasswordEntry object if found, None otherwise
        """
        session = self.get_session()
        try:
            entry = session.query(PasswordEntry).filter(
                PasswordEntry.id == entry_id
            ).first()

            if entry:
                for key, value in kwargs.items():
                    if hasattr(entry, key):
                        setattr(entry, key, value)
                entry.modified_at = datetime.utcnow()
                session.commit()
                session.refresh(entry)
                logger.info(f"Updated entry {entry_id}")

            return entry
        finally:
            session.close()

    def delete_entry(self, entry_id: str) -> bool:
        """Delete a password entry.

        Args:
            entry_id: Entry ID

        Returns:
            True if deleted, False if not found
        """
        session = self.get_session()
        try:
            entry = session.query(PasswordEntry).filter(
                PasswordEntry.id == entry_id
            ).first()

            if entry:
                session.delete(entry)
                session.commit()
                logger.info(f"Deleted entry {entry_id}")
                return True

            return False
        finally:
            session.close()

    def mark_entry_accessed(self, entry_id: str) -> None:
        """Mark an entry as accessed.

        Args:
            entry_id: Entry ID
        """
        session = self.get_session()
        try:
            entry = session.query(PasswordEntry).filter(
                PasswordEntry.id == entry_id
            ).first()

            if entry:
                entry.mark_accessed()
                session.commit()
        finally:
            session.close()
