"""
Main CLI application using Click.
"""

import click
import sys
from pathlib import Path
from typing import Optional
import pyperclip

from ..core.password_manager import PasswordManager
from ..core.vault import VaultLockedError
from ..core.authentication import AuthenticationError
from ..config.settings import get_settings
from ..utils.logger import setup_logging
from .session import SessionManager


# Global password manager instance
_pm: Optional[PasswordManager] = None
_session_manager = SessionManager()


def get_password_manager() -> PasswordManager:
    """Get or create the password manager instance.

    Automatically restores session from file if exists.
    """
    global _pm
    if _pm is None:
        settings = get_settings()
        _pm = PasswordManager(
            database_url=settings.database_url,
            common_passwords_file=settings.common_passwords_file
        )

        # Try to restore session
        session = _session_manager.load_session()
        if session:
            try:
                # Auto-login with stored credentials
                success = _pm.login(session["username"], session["master_password"])
                if not success:
                    # Session invalid, clear it
                    _session_manager.clear_session()
            except Exception:
                # Session corrupted, clear it
                _session_manager.clear_session()

    return _pm


@click.group()
@click.version_option(version='1.0.0')
@click.option('--debug', is_flag=True, help='Enable debug logging')
def cli(debug: bool):
    """🔐 Password Manager - Secure password storage and generation

    A professional-grade password manager with AES-256-GCM encryption,
    PBKDF2 key derivation, and HIBP breach detection.
    """
    # Setup logging
    settings = get_settings()
    log_level = "DEBUG" if debug else settings.log_level
    setup_logging(
        log_level=log_level,
        log_file=settings.log_file if not debug else None,
        console_output=True
    )


# ==================== User Management ====================

@cli.group()
def user():
    """User account management commands."""
    pass


@user.command('create')
@click.option('--username', '-u', prompt=True, help='Username for the vault')
@click.password_option('--password', '-p', confirmation_prompt=True, help='Master password')
def user_create(username: str, password: str):
    """Create a new user account."""
    try:
        pm = get_password_manager()

        if pm._auth.user_exists(username):
            click.secho(f"✗ User '{username}' already exists", fg='red', err=True)
            sys.exit(1)

        pm.create_user(username, password)
        click.secho(f"✓ User '{username}' created successfully!", fg='green')
        click.echo("\nYou can now login with: password-manager login")

    except ValueError as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Unexpected error: {e}", fg='red', err=True)
        sys.exit(1)


# ==================== Session Management ====================

@cli.command()
@click.option('--username', '-u', prompt=True, help='Username')
@click.password_option('--password', '-p', help='Master password')
def login(username: str, password: str):
    """Login to the password vault."""
    try:
        pm = get_password_manager()

        if pm.is_logged_in():
            click.secho("Already logged in. Logout first to switch users.", fg='yellow')
            return

        if pm.login(username, password):
            # Save session for future commands
            _session_manager.save_session(
                user_id=pm._current_user_id,
                username=username,
                master_password=password
            )

            click.secho("✓ Login successful!", fg='green')
            click.echo("\nAvailable commands:")
            click.echo("  - password-manager add      Add a new password")
            click.echo("  - password-manager list     List all passwords")
            click.echo("  - password-manager get      Get a specific password")
            click.echo("  - password-manager generate Generate a password")
            click.echo("  - password-manager logout   Logout")
        else:
            click.secho("✗ Invalid username or password", fg='red', err=True)
            sys.exit(1)

    except AuthenticationError as e:
        click.secho(f"✗ Authentication error: {e}", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
def logout():
    """Logout and lock the vault."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.echo("Not logged in.")
            return

        pm.logout()

        # Clear session file
        _session_manager.clear_session()

        click.secho("✓ Logged out successfully", fg='green')

    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


# ==================== Password Management ====================

@cli.command()
@click.option('--website', '-w', prompt=True, help='Website URL or service name')
@click.option('--username', '-u', prompt=True, help='Username or email')
@click.password_option('--password', '-p', required=False, help='Password (leave empty to generate)')
@click.option('--generate', '-g', is_flag=True, help='Generate a strong password')
@click.option('--length', '-l', default=16, help='Length of generated password')
@click.option('--category', '-c', help='Category (e.g., work, personal, banking)')
@click.option('--notes', '-n', help='Additional notes')
def add(
    website: str,
    username: str,
    password: Optional[str],
    generate: bool,
    length: int,
    category: Optional[str],
    notes: Optional[str]
):
    """Add a new password entry."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.secho("✗ You must be logged in first", fg='red', err=True)
            click.echo("Run: password-manager login")
            sys.exit(1)

        # Generate password if requested or if none provided
        if generate or not password:
            password = pm.generate_password(length=length)
            click.echo(f"\n📝 Generated password: {password}")

        # Validate password
        validation = pm.validate_password(password, check_hibp=True)

        if validation["warnings"]:
            click.secho("\n⚠️  Password warnings:", fg='yellow')
            for warning in validation["warnings"]:
                click.echo(f"  - {warning}")

        if not validation["is_valid"]:
            click.secho("\n✗ Password has issues:", fg='red')
            for issue in validation["issues"]:
                click.echo(f"  - {issue}")

            if not click.confirm("\nDo you want to save it anyway?"):
                click.echo("Aborted.")
                return

        # Save password
        entry_id = pm.add_password(
            website=website,
            username=username,
            password=password,
            notes=notes,
            category=category
        )

        click.secho(f"\n✓ Password saved successfully!", fg='green')
        click.echo(f"Entry ID: {entry_id}")

        # Copy to clipboard
        if click.confirm("\nCopy password to clipboard?", default=True):
            try:
                pyperclip.copy(password)
                click.echo("✓ Copied to clipboard (will clear in 30 seconds)")
            except:
                click.echo("⚠️  Could not copy to clipboard")

    except ValueError as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)
    except VaultLockedError:
        click.secho("✗ Vault is locked. Please login again.", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Unexpected error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.option('--category', '-c', help='Filter by category')
@click.option('--search', '-s', help='Search term')
def list(category: Optional[str], search: Optional[str]):
    """List all password entries."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.secho("✗ You must be logged in first", fg='red', err=True)
            sys.exit(1)

        if search:
            entries = pm.search_passwords(search)
            click.echo(f"\n🔍 Search results for '{search}':\n")
        else:
            entries = pm.list_passwords()
            click.echo("\n📋 All password entries:\n")

        if not entries:
            click.echo("No entries found.")
            return

        # Display entries
        for entry in entries:
            if category and entry.get('category') != category:
                continue

            click.echo(f"🔑 {entry['website']}")
            click.echo(f"   ID: {entry['id']}")
            click.echo(f"   Username: {entry['username']}")
            if entry.get('category'):
                click.echo(f"   Category: {entry['category']}")
            click.echo(f"   Created: {entry['created_at']}")
            if entry.get('last_accessed'):
                click.echo(f"   Last accessed: {entry['last_accessed']}")
            click.echo()

    except VaultLockedError:
        click.secho("✗ Vault is locked. Please login again.", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.argument('entry_id')
@click.option('--copy', '-c', is_flag=True, help='Copy password to clipboard')
@click.option('--show', '-s', is_flag=True, help='Show password in terminal')
def get(entry_id: str, copy: bool, show: bool):
    """Get a specific password entry."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.secho("✗ You must be logged in first", fg='red', err=True)
            sys.exit(1)

        # Get entry details
        details = pm.get_entry_details(entry_id)
        if not details:
            click.secho(f"✗ Entry not found: {entry_id}", fg='red', err=True)
            sys.exit(1)

        # Display entry info
        click.echo(f"\n🔑 {details['website']}")
        click.echo(f"   Username: {details['username']}")
        if details.get('category'):
            click.echo(f"   Category: {details['category']}")
        click.echo(f"   Created: {details['created_at']}")
        click.echo()

        # Get password
        password = pm.get_password(entry_id)
        if not password:
            click.secho("✗ Could not retrieve password", fg='red', err=True)
            sys.exit(1)

        # Show or copy password
        if show:
            click.echo(f"Password: {password}")
        elif copy or click.confirm("Copy password to clipboard?", default=True):
            try:
                pyperclip.copy(password)
                click.secho("✓ Password copied to clipboard", fg='green')
            except:
                click.echo(f"⚠️  Could not copy to clipboard. Password: {password}")
        else:
            click.echo(f"Password: {password}")

    except VaultLockedError:
        click.secho("✗ Vault is locked. Please login again.", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.argument('entry_id')
@click.option('--website', '-w', help='New website')
@click.option('--username', '-u', help='New username')
@click.password_option('--password', '-p', required=False, help='New password')
@click.option('--category', '-c', help='New category')
def update(
    entry_id: str,
    website: Optional[str],
    username: Optional[str],
    password: Optional[str],
    category: Optional[str]
):
    """Update a password entry."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.secho("✗ You must be logged in first", fg='red', err=True)
            sys.exit(1)

        success = pm.update_password(
            entry_id=entry_id,
            new_website=website,
            new_username=username,
            new_password=password,
            new_category=category
        )

        if success:
            click.secho("✓ Entry updated successfully", fg='green')
        else:
            click.secho(f"✗ Entry not found: {entry_id}", fg='red', err=True)
            sys.exit(1)

    except VaultLockedError:
        click.secho("✗ Vault is locked. Please login again.", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.argument('entry_id')
@click.confirmation_option(prompt='Are you sure you want to delete this entry?')
def delete(entry_id: str):
    """Delete a password entry."""
    try:
        pm = get_password_manager()

        if not pm.is_logged_in():
            click.secho("✗ You must be logged in first", fg='red', err=True)
            sys.exit(1)

        success = pm.delete_password(entry_id)

        if success:
            click.secho("✓ Entry deleted successfully", fg='green')
        else:
            click.secho(f"✗ Entry not found: {entry_id}", fg='red', err=True)
            sys.exit(1)

    except VaultLockedError:
        click.secho("✗ Vault is locked. Please login again.", fg='red', err=True)
        sys.exit(1)
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


# ==================== Password Utilities ====================

@cli.command()
@click.option('--length', '-l', default=16, help='Password length')
@click.option('--count', '-n', default=1, help='Number of passwords to generate')
def generate(length: int, count: int):
    """Generate secure random passwords."""
    try:
        pm = get_password_manager()

        click.echo(f"\n🎲 Generated password(s) ({length} characters):\n")

        for i in range(count):
            password = pm.generate_password(length=length)
            click.echo(f"{i+1}. {password}")

            # Show strength assessment
            validation = pm.validate_password(password, check_hibp=False)
            strength = "Strong" if validation["is_valid"] else "Weak"
            entropy = validation["entropy"]
            click.echo(f"   Strength: {strength} (entropy: {entropy:.1f} bits)\n")

    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.argument('password')
@click.option('--no-hibp', is_flag=True, help='Skip HIBP breach check')
def check(password: str, no_hibp: bool):
    """Check password strength and security."""
    try:
        pm = get_password_manager()

        click.echo("\n🔍 Analyzing password...\n")

        validation = pm.validate_password(password, check_hibp=not no_hibp)

        # Show entropy
        click.echo(f"Entropy: {validation['entropy']:.1f} bits")
        click.echo(f"Score: {validation['score']}/100")

        # Show character composition
        comp = validation['composition']
        click.echo("\nCharacter composition:")
        click.echo(f"  - Lowercase: {'✓' if comp['has_lowercase'] else '✗'}")
        click.echo(f"  - Uppercase: {'✓' if comp['has_uppercase'] else '✗'}")
        click.echo(f"  - Digits: {'✓' if comp['has_digits'] else '✗'}")
        click.echo(f"  - Special: {'✓' if comp['has_special'] else '✗'}")

        # Show issues
        if validation['issues']:
            click.secho("\n✗ Issues:", fg='red')
            for issue in validation['issues']:
                click.echo(f"  - {issue}")

        # Show warnings
        if validation['warnings']:
            click.secho("\n⚠️  Warnings:", fg='yellow')
            for warning in validation['warnings']:
                click.echo(f"  - {warning}")

        # Show passed checks
        if validation['passed_checks']:
            click.secho("\n✓ Passed checks:", fg='green')
            for check in validation['passed_checks']:
                click.echo(f"  - {check}")

        # Overall verdict
        if validation['is_valid']:
            click.secho("\n✓ Password is strong and secure!", fg='green')
        else:
            click.secho("\n✗ Password should be improved", fg='red')

    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


@cli.command()
@click.argument('phrase')
def passphrase(phrase: str):
    """Generate a password from a phrase using leet-speak."""
    try:
        pm = get_password_manager()

        password = pm.generate_passphrase(phrase)

        click.echo(f"\n📝 Leet-speak password: {password}")

        # Validate
        validation = pm.validate_password(password)
        strength = "Strong" if validation["is_valid"] else "Weak"
        click.echo(f"   Strength: {strength} (entropy: {validation['entropy']:.1f} bits)")

        if not validation["is_valid"]:
            click.secho("\n⚠️  Consider using a longer phrase for better security", fg='yellow')

    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()
