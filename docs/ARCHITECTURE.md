# Architecture Documentation

## Overview

This password manager follows **Clean Architecture** principles with clear separation of concerns across multiple layers.

## Project Structure

```
Password_Manager/
│
├── src/                          # Source code
│   ├── cli/                      # Command-line interface
│   │   ├── __init__.py
│   │   └── main.py               # Click-based CLI
│   │
│   ├── core/                     # Business logic
│   │   ├── __init__.py
│   │   ├── password_manager.py   # Main facade
│   │   ├── vault.py              # Password vault
│   │   └── authentication.py     # User authentication
│   │
│   ├── crypto/                   # Cryptographic services
│   │   ├── __init__.py
│   │   ├── encryption.py         # AES-256-GCM encryption
│   │   ├── key_derivation.py     # PBKDF2 key derivation
│   │   └── secure_random.py      # CSPRNG wrapper
│   │
│   ├── database/                 # Data persistence
│   │   ├── __init__.py
│   │   ├── models.py             # SQLAlchemy models
│   │   ├── repository.py         # Repository pattern
│   │   └── migrations/           # Database migrations
│   │
│   ├── utils/                    # Utilities
│   │   ├── __init__.py
│   │   ├── validators.py         # Password validation
│   │   ├── generators.py         # Password generation
│   │   └── logger.py             # Logging configuration
│   │
│   └── config/                   # Configuration
│       ├── __init__.py
│       └── settings.py           # Application settings
│
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests
│   ├── integration/              # Integration tests
│   └── fixtures/                 # Test fixtures
│
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # This file
│   └── SECURITY.md               # Security documentation
│
├── data/                         # Data files
│   └── data.csv                  # Common passwords database
│
├── logs/                         # Log files (gitignored)
├── .env                          # Environment variables (gitignored)
├── .env.example                  # Environment template
├── requirements.txt              # Python dependencies
├── pyproject.toml                # Project configuration
└── README.md                     # User documentation
```

## Architectural Layers

### 1. Presentation Layer (CLI)

**Location**: `src/cli/`

**Responsibilities**:
- User interaction via command-line interface
- Input validation and formatting
- Output display and error handling

**Key Components**:
- `main.py`: Click-based CLI with commands for user management, password operations, and utilities

**Dependencies**: Core layer only

### 2. Core Layer (Business Logic)

**Location**: `src/core/`

**Responsibilities**:
- Password vault management
- User authentication
- Business rules and workflows
- Orchestration of other services

**Key Components**:
- `PasswordManager`: Main facade coordinating all services
- `Vault`: Secure password storage and retrieval
- `AuthenticationService`: User authentication and session management

**Dependencies**: Crypto layer, Database layer, Utils layer

### 3. Crypto Layer (Cryptographic Services)

**Location**: `src/crypto/`

**Responsibilities**:
- Encryption and decryption (AES-256-GCM)
- Key derivation (PBKDF2-HMAC-SHA256)
- Secure random generation (CSPRNG)

**Key Components**:
- `EncryptionService`: Authenticated encryption with GCM
- `KeyDerivationService`: Password-based key derivation
- `SecureRandomGenerator`: Cryptographically secure randomness

**Dependencies**: None (pure cryptographic operations)

### 4. Database Layer (Data Persistence)

**Location**: `src/database/`

**Responsibilities**:
- Data models (SQLAlchemy ORM)
- Database operations (Repository pattern)
- Query abstraction

**Key Components**:
- `User`: User model with master password hash
- `PasswordEntry`: Encrypted password entry model
- `UserRepository`: User CRUD operations
- `PasswordRepository`: Password entry CRUD operations

**Dependencies**: None (pure data access)

### 5. Utils Layer (Utilities)

**Location**: `src/utils/`

**Responsibilities**:
- Password validation (entropy, HIBP, common passwords)
- Password generation
- Logging configuration

**Key Components**:
- `PasswordValidator`: Multi-layer password validation
- `PasswordGenerator`: Secure password generation
- Logging utilities with sensitive data filtering

**Dependencies**: Crypto layer for secure random generation

## Design Patterns

### Repository Pattern

Used in `database/repository.py` to abstract database operations:

```python
class PasswordRepository(Repository):
    def create_entry(...) -> PasswordEntry
    def get_entry_by_id(...) -> Optional[PasswordEntry]
    def search_entries(...) -> List[PasswordEntry]
    def update_entry(...) -> bool
    def delete_entry(...) -> bool
```

**Benefits**:
- Decouples business logic from data access
- Easy to mock for testing
- Can switch database implementations

### Facade Pattern

`PasswordManager` acts as a facade to simplify the interface:

```python
pm = PasswordManager(database_url="sqlite:///passwords.db")
pm.login("username", "master_password")
pm.add_password("example.com", "user", "pass")
```

**Benefits**:
- Simple API for complex subsystems
- Single entry point for all operations

### Dependency Injection

Services receive dependencies through constructors:

```python
vault = Vault(
    user_id=user_id,
    master_password=password,
    encryption_service=encryption_service,
    kdf_service=kdf_service,
    password_repo=password_repo
)
```

**Benefits**:
- Loose coupling
- Easy testing with mocks
- Flexible configuration

## Data Flow

### Adding a Password

```
CLI (add command)
    ↓
PasswordManager.add_password()
    ↓
Vault.add_password()
    ↓
├─→ KeyDerivationService.derive_key()    # Derive encryption key
│
├─→ EncryptionService.encrypt()          # Encrypt password
│
└─→ PasswordRepository.create_entry()     # Store in database
```

### Retrieving a Password

```
CLI (get command)
    ↓
PasswordManager.get_password()
    ↓
Vault.get_password()
    ↓
├─→ PasswordRepository.get_entry_by_id()  # Fetch from database
│
├─→ KeyDerivationService.derive_key()     # Re-derive key using stored salt
│
└─→ EncryptionService.decrypt()           # Decrypt password
```

### Authentication Flow

```
CLI (login command)
    ↓
PasswordManager.login()
    ↓
AuthenticationService.authenticate()
    ↓
├─→ UserRepository.get_user_by_username() # Fetch user
│
├─→ KeyDerivationService.verify_password() # Verify master password
│
├─→ Vault (created and unlocked)          # Create session vault
│
└─→ Session established
```

## Security Architecture

See [SECURITY.md](SECURITY.md) for detailed security documentation.

**Key Security Features**:
- AES-256-GCM authenticated encryption
- PBKDF2 with 200,000 iterations
- Unique salt and nonce per encryption
- Master password never stored
- Automatic session locking after timeout
- Rate limiting on failed login attempts

## Database Schema

### Users Table

| Column                | Type      | Description                     |
|-----------------------|-----------|---------------------------------|
| id                    | String(36)| UUID primary key                |
| username              | String    | Unique username                 |
| master_password_hash  | Binary    | PBKDF2 hash of master password  |
| salt                  | Binary    | Salt for key derivation         |
| failed_attempts       | Integer   | Failed login counter            |
| locked_until          | DateTime  | Account lock timestamp          |
| created_at            | DateTime  | Creation timestamp              |
| modified_at           | DateTime  | Last modification timestamp     |

### Passwords Table

| Column             | Type       | Description                          |
|--------------------|------------|--------------------------------------|
| id                 | String(36) | UUID primary key                     |
| user_id            | String(36) | Foreign key to users                 |
| website            | String     | Website URL or service name          |
| username           | String     | Username for the service             |
| encrypted_password | Binary     | AES-GCM encrypted password           |
| salt               | Binary     | Salt for this entry's key derivation |
| nonce              | Binary     | AES-GCM nonce                        |
| tag                | Binary     | GCM authentication tag               |
| encrypted_notes    | Binary     | Optional encrypted notes             |
| category           | String     | Optional category                    |
| created_at         | DateTime   | Creation timestamp                   |
| modified_at        | DateTime   | Last modification timestamp          |
| last_accessed      | DateTime   | Last access timestamp                |

## Configuration

Configuration is loaded from environment variables with fallback defaults:

```python
DATABASE_URL=sqlite:///passwords.db
SESSION_TIMEOUT=300
MAX_LOGIN_ATTEMPTS=5
LOCK_DURATION=900
KDF_ITERATIONS=200000
LOG_LEVEL=INFO
```

See `.env.example` for all configuration options.

## Testing Strategy

### Unit Tests
- Test individual components in isolation
- Mock external dependencies
- Focus on business logic and edge cases

### Integration Tests
- Test component interactions
- Use test database
- Verify end-to-end workflows

### Coverage Target
- Minimum 80% code coverage
- 100% coverage for cryptographic operations

## Future Enhancements

### Planned Features
- **Web interface**: REST API + React frontend
- **Cloud sync**: Encrypted sync across devices
- **2FA support**: TOTP integration
- **Password sharing**: Secure sharing between users
- **Audit log**: Track all vault operations
- **Browser extensions**: Auto-fill support

### Scalability Considerations
- **PostgreSQL support**: Already implemented via SQLAlchemy
- **Horizontal scaling**: Stateless design enables load balancing
- **Caching**: Add Redis for session management
- **Microservices**: Split into auth, vault, and sync services

## Performance Considerations

### Key Derivation
- PBKDF2 with 200,000 iterations takes ~0.2 seconds
- Acceptable for interactive use
- Can be increased for higher security

### Database
- Indexed columns: username, user_id, website, category
- Encrypted password entries are stored as binary blobs
- No full-text search on encrypted data (by design)

### Memory Management
- Master key cleared from memory on vault lock
- Session timeout prevents indefinite unlocked state
- Python garbage collection handles cleanup

## Dependencies

### Core Dependencies
- `cryptography`: Industry-standard cryptographic primitives
- `sqlalchemy`: ORM and database abstraction
- `click`: CLI framework
- `requests`: HIBP API integration
- `python-dotenv`: Environment configuration

### Why These Choices?
- **cryptography**: FIPS-compliant, well-audited, actively maintained
- **sqlalchemy**: Database-agnostic, mature ORM
- **click**: Pythonic, composable, well-documented
- All dependencies are stable, widely-used, and security-focused

## Deployment

### Local Development
```bash
pip install -r requirements-dev.txt
python -m src.cli.main --help
```

### Production
```bash
pip install -r requirements.txt
export DATABASE_URL=postgresql://user:pass@localhost/pwmanager
password-manager user create
password-manager login
```

### Docker (Future)
```dockerfile
FROM python:3.11-slim
COPY . /app
RUN pip install -r requirements.txt
ENTRYPOINT ["password-manager"]
```

## Maintenance

### Adding a New Feature
1. Add business logic to `src/core/`
2. Add CLI commands to `src/cli/main.py`
3. Add tests to `tests/unit/` and `tests/integration/`
4. Update documentation

### Database Migrations
Currently manual schema changes. Future: Alembic integration.

### Security Updates
- Monitor `cryptography` security advisories
- Run `safety check` regularly
- Update dependencies monthly

---

**Last Updated**: 2024-10-29
**Version**: 1.0.0
