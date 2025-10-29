# Contributing to Password Manager

Thank you for considering contributing to this project! We welcome contributions from the community.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Code Style](#code-style)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)

## Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

**Unacceptable behavior includes:**
- Harassment, trolling, or derogatory comments
- Publishing others' private information
- Other conduct which could reasonably be considered inappropriate

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Basic understanding of cryptography concepts
- Familiarity with command-line interfaces

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Password_Manager.git
   cd Password_Manager
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements-dev.txt
   ```

4. **Set Up Pre-commit Hooks** (optional but recommended)
   ```bash
   pre-commit install
   ```

5. **Create .env File**
   ```bash
   cp .env.example .env
   # Edit .env as needed
   ```

6. **Verify Setup**
   ```bash
   # Run tests
   pytest

   # Try the CLI
   python -m src.cli.main --help
   ```

## Making Changes

### Branch Naming

Use descriptive branch names:
- `feature/add-2fa-support`
- `fix/encryption-bug`
- `docs/improve-architecture-doc`
- `refactor/simplify-vault-logic`

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples**:
```
feat(cli): add export command for encrypted backup

- Implement vault export to JSON
- Add AES-256-GCM encryption for exports
- Include tests for export functionality

Closes #123
```

```
fix(crypto): prevent nonce reuse in concurrent encryptions

Use thread-local storage for nonce counter to avoid race conditions
when encrypting multiple passwords simultaneously.

Fixes #456
```

## Testing

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/unit/test_encryption.py

# With coverage
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

### Writing Tests

- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Use `pytest` fixtures for setup/teardown
- Aim for >80% code coverage
- Test edge cases and error handling

**Example Test**:
```python
import pytest
from src.crypto.encryption import EncryptionService

class TestEncryptionService:
    @pytest.fixture
    def service(self):
        return EncryptionService()

    def test_encrypt_decrypt_roundtrip(self, service):
        key = os.urandom(32)
        plaintext = "test"

        encrypted = service.encrypt(plaintext, key)
        decrypted = service.decrypt(encrypted, key)

        assert decrypted.decode('utf-8') == plaintext
```

## Code Style

### Python Style Guide

We follow **PEP 8** with some modifications:
- Line length: 100 characters (not 79)
- Use type hints for all functions
- Use docstrings (Google style)

### Formatting Tools

**Black** (automatic formatting):
```bash
black src/ tests/
```

**isort** (import sorting):
```bash
isort src/ tests/
```

**Linting**:
```bash
flake8 src/
pylint src/
```

**Type Checking**:
```bash
mypy src/
```

### Docstring Style

Use Google-style docstrings:

```python
def derive_key(password: str, salt: bytes, iterations: int = 200000) -> bytes:
    """Derive an encryption key from a password using PBKDF2.

    Args:
        password: The password to derive from
        salt: Cryptographic salt (must be unique)
        iterations: Number of PBKDF2 iterations (min 100,000)

    Returns:
        The derived encryption key (32 bytes)

    Raises:
        ValueError: If iterations < 100,000

    Example:
        >>> salt = os.urandom(32)
        >>> key = derive_key("my_password", salt)
        >>> len(key)
        32
    """
    # Implementation...
```

## Submitting Changes

### Pull Request Process

1. **Update Your Fork**
   ```bash
   git remote add upstream https://github.com/SephyrothC/Password_Manager.git
   git fetch upstream
   git rebase upstream/main
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/my-feature
   ```

3. **Make Changes**
   - Write code
   - Add tests
   - Update documentation

4. **Test Locally**
   ```bash
   pytest
   black src/ tests/
   flake8 src/
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add my feature"
   ```

6. **Push to Fork**
   ```bash
   git push origin feature/my-feature
   ```

7. **Create Pull Request**
   - Go to GitHub and create PR
   - Fill out the PR template
   - Link related issues
   - Wait for review

### Pull Request Checklist

- [ ] Code follows style guidelines (Black, PEP 8)
- [ ] Tests added and passing (>80% coverage)
- [ ] Documentation updated (README, ARCHITECTURE, etc.)
- [ ] Commit messages follow Conventional Commits
- [ ] No merge conflicts with main branch
- [ ] Security implications considered
- [ ] CHANGELOG.md updated (for significant changes)

## Reporting Bugs

### Before Submitting

1. Check existing issues for duplicates
2. Verify the bug exists in the latest version
3. Collect relevant information:
   - Python version
   - Operating system
   - Steps to reproduce
   - Expected vs actual behavior

### Bug Report Template

```markdown
**Bug Description**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Run command '...'
2. Enter input '...'
3. See error

**Expected Behavior**
What should have happened.

**Actual Behavior**
What actually happened.

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11.2]
- Password Manager version: [e.g., 1.0.0]

**Additional Context**
Any other relevant information.
```

## Feature Requests

We welcome feature suggestions! Before submitting:

1. Check if the feature already exists or is planned
2. Consider if it fits the project's scope
3. Think about security implications

### Feature Request Template

```markdown
**Feature Description**
A clear description of the feature.

**Use Case**
Why is this feature needed? What problem does it solve?

**Proposed Implementation**
How could this be implemented? (optional)

**Alternatives Considered**
What alternatives have you considered?

**Additional Context**
Mockups, examples, or references.
```

## Security

**DO NOT** report security vulnerabilities via GitHub issues.

Instead, email: [security-email@example.com]

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We will respond within 48 hours.

## Development Guidelines

### Security-First Mindset

- Never log passwords or encryption keys
- Use constant-time comparisons for secrets
- Validate all user input
- Use parameterized queries (SQLAlchemy handles this)
- Follow OWASP best practices

### Performance Considerations

- PBKDF2 is intentionally slow (~0.2s)
- Avoid N+1 queries in repositories
- Use database indexing appropriately
- Profile before optimizing

### Backwards Compatibility

- Maintain API compatibility within major versions
- Document breaking changes clearly
- Provide migration guides for major versions

## Questions?

Feel free to open a Discussion on GitHub or reach out via email.

---

**Thank you for contributing!** 🎉

Your time and effort help make this project better for everyone.
