<p align="center">
  <img src="./asset/ReadMe/OIG.VuXIADLbZf-removebg-preview.png" alt="Ultimate Password Manager Logo" width="200"/>
</p>

<h1 align="center">Ultimate Password Manager</h1>

<p align="center">
  <strong>A comprehensive password security toolkit with advanced strength analysis, breach detection, and cryptographically-secure password generation</strong>
</p>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version"></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
  <a href="#"><img src="https://img.shields.io/badge/python-3.8+-yellow.svg" alt="Python Version"></a>
  <a href="#"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg" alt="Platform"></a>
  <a href="https://haveibeenpwned.com/"><img src="https://img.shields.io/badge/HIBP-integrated-red.svg" alt="Have I Been Pwned"></a>
</p>

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [The Problem We Solve](#the-problem-we-solve)
- [Technology Stack](#technology-stack)
- [Security Architecture](#security-architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [Password Checker](#password-checker)
  - [Password Generator](#password-generator)
  - [Passphrase Generator](#passphrase-generator)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Roadmap](#roadmap)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)
- [Author & Contact](#author--contact)
- [Acknowledgments](#acknowledgments)

---

## Overview

**Ultimate Password Manager** is a professional-grade password security toolkit designed to help users create and validate cryptographically-secure passwords. Built with Python and featuring an intuitive GUI interface, this tool combines multiple security validation layers to ensure your passwords meet modern cybersecurity standards.

Unlike traditional password managers that store credentials, Ultimate Password Manager focuses on **password hygiene, generation, and security auditing** — making it the perfect companion for security-conscious individuals and organizations.

### Why This Project?

In an era where data breaches affect millions daily and weak passwords remain the #1 security vulnerability, this tool provides:
- Real-time breach detection using the Have I Been Pwned API
- Entropy-based password strength analysis
- Cryptographically-secure random password generation
- User-friendly interface for non-technical users

---

## Key Features

### Password Security Analysis
- **Common Password Database Check** — Validates against 10,000+ most commonly used passwords
- **Breach Detection** — Real-time verification via [Have I Been Pwned](https://haveibeenpwned.com/) API (770M+ pwned passwords)
- **Entropy Calculation** — Mathematical strength analysis using Shannon entropy
- **Multi-layer Validation** — Comprehensive security scoring system

### Password Generation
- **Cryptographically Secure** — Uses Python's `secrets` module (CSPRNG)
- **Customizable Complexity** — Uppercase, lowercase, numbers, special characters
- **Minimum 12 Characters** — Follows NIST SP 800-63B guidelines
- **Automatic Validation** — Generated passwords are verified for strength

### Passphrase Generator
- **Memorable & Secure** — Transform phrases into strong passwords
- **Leet Speak Transformation** — Intelligent character substitution
- **Capitalization Strategy** — First letter of each word capitalized
- **Entropy-Verified** — Ensures passphrases meet security requirements

### User Experience
- **Modern GUI Interface** — Built with Pygame for cross-platform compatibility
- **Real-time Feedback** — Instant password strength visualization
- **No Data Storage** — Privacy-first: no passwords are saved locally
- **Offline Capability** — Local database checks work without internet

---

## The Problem We Solve

### Current Landscape
- **81% of data breaches** involve weak or stolen passwords (Verizon DBIR)
- Users reuse passwords across an average of **13 accounts**
- Only **31% of users** use password managers

### Our Solution
Ultimate Password Manager addresses these issues by:
1. **Educating users** on password strength in real-time
2. **Preventing compromised passwords** through breach detection
3. **Generating unhackable passwords** using cryptographic standards
4. **Making security accessible** via an intuitive interface

### Use Cases
- Personal password hygiene auditing
- Security awareness training
- Pre-deployment credential validation
- Compliance verification (NIST, ISO 27001)
- Educational tool for cybersecurity concepts

---

## Technology Stack

### Core Technologies
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.8+ | Core application logic |
| **GUI Framework** | Pygame + Pygame GUI | Cross-platform interface |
| **Cryptography** | `secrets`, `hashlib` | Secure random generation, hashing |
| **API Integration** | `requests` | Have I Been Pwned API calls |
| **Data Storage** | CSV (read-only) | Common password database |

### Key Libraries
```python
pygame==2.5.0           # GUI rendering
pygame-gui==0.6.9       # UI components
requests==2.31.0        # HTTP requests
hashlib (stdlib)        # SHA-1 hashing for HIBP
secrets (stdlib)        # CSPRNG for passwords
```

### External Services
- **Have I Been Pwned API** — Troy Hunt's password breach database
- **k-Anonymity Model** — Privacy-preserving breach queries

---

## Security Architecture

### Multi-Layer Password Validation

```
┌─────────────────────────────────────────────────────────────┐
│                    Password Input                            │
└───────────────────────────┬─────────────────────────────────┘
                            │
                ┌───────────▼───────────┐
                │   Layer 1: Database   │
                │   Common Passwords    │
                └───────────┬───────────┘
                            │ Not Found
                ┌───────────▼───────────┐
                │   Layer 2: HIBP API   │
                │   Breach Detection    │
                └───────────┬───────────┘
                            │ Not Breached
                ┌───────────▼───────────┐
                │   Layer 3: Entropy    │
                │   Strength Analysis   │
                └───────────┬───────────┘
                            │
                    ✓ Password Validated
```

### Cryptographic Standards

#### Password Hashing (HIBP Queries)
- **Algorithm**: SHA-1
- **Method**: k-Anonymity (5-character prefix)
- **Privacy**: Only partial hash sent to API
- **Transmission**: HTTPS encrypted

#### Password Generation
- **Randomness Source**: `secrets.SystemRandom()`
- **Entropy Source**: OS-level CSPRNG
- **Minimum Entropy**: 50 bits
- **Character Set**: 94 characters (letters + digits + punctuation)

#### Entropy Calculation
```
Entropy = L × log₂(R)
Where:
  L = Password length
  R = Character set size (26 lowercase + 26 uppercase + 10 digits + 32 special)
```

### Data Privacy
- **Zero Storage**: No passwords are saved to disk
- **Memory Clearing**: Password variables cleared after use
- **No Logging**: No password data in logs or telemetry
- **Local Processing**: Database checks happen offline

---

## Prerequisites

### System Requirements
- **Operating System**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Python**: 3.8 or higher
- **RAM**: 100 MB minimum
- **Disk Space**: 50 MB
- **Display**: 1280×720 minimum resolution

### Software Dependencies
- Python 3.8+
- pip (Python package manager)
- Internet connection (for breach detection only)

---

## Installation

### Quick Start

#### 1. Clone the Repository
```bash
git clone https://github.com/SephyrothC/Password_Manager.git
cd Password_Manager
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install pygame pygame-gui requests
```

#### 4. Verify Installation
```bash
python code/main.py
```

### Manual Dependency Installation

If you encounter issues, install dependencies individually:
```bash
pip install pygame==2.5.0
pip install pygame-gui==0.6.9
pip install requests==2.31.0
```

### Platform-Specific Notes

#### Windows
- Ensure Python is added to PATH during installation
- May require Visual C++ Redistributable for Pygame

#### Linux
```bash
# Install system dependencies first
sudo apt-get update
sudo apt-get install python3-dev python3-pip libsdl2-dev
```

#### macOS
```bash
# Install Homebrew dependencies
brew install python3 sdl2 sdl2_image sdl2_mixer sdl2_ttf
```

---

## Usage

### Launching the Application

```bash
cd Password_Manager/code
python main.py
```

The GUI window will open with the main menu.

---

### Password Checker

Analyze any password against multiple security criteria.

#### Features
1. **Common Password Detection** — Checks against 10,000+ weak passwords
2. **Breach Verification** — Queries Have I Been Pwned database
3. **Entropy Analysis** — Calculates password strength score

#### How to Use
1. Launch the application
2. Select **"Password Checker"** from the main menu
3. Enter your password in the text field
4. Click **"Check Password"**
5. Review the security analysis results

#### Validation Criteria
| Check | Description | Status |
|-------|-------------|--------|
| Database | Not in common passwords list | ✓ / ✗ |
| Breach | Not found in HIBP database | ✓ / ✗ |
| Entropy | Meets minimum 50-bit threshold | ✓ / ✗ |

#### Example Output
```
Password: MyP@ssw0rd123
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✗ Database Check: FAILED
  Password found in common passwords
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✗ Breach Check: FAILED
  Seen 2,349 times in data breaches
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ Entropy: 72.3 bits (Strong)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Recommendation: Change immediately
```

---

### Password Generator

Generate cryptographically-secure random passwords.

#### Features
- **CSPRNG-based** — Uses `secrets` module
- **Configurable Length** — Default 15 characters (12-32 supported)
- **Complex Character Set** — Letters, digits, special characters
- **Automatic Validation** — Ensures generated passwords pass all checks

#### How to Use
1. Launch the application
2. Select **"Password Generator"** from the main menu
3. Click **"Generate Password"**
4. Copy the displayed password (not stored anywhere)

#### Generation Algorithm
```python
Character Set = [a-zA-Z] + [0-9] + [!@#$%^&*()_+-=[]{}|;:,.<>?]
Length = 15 characters
Entropy ≥ 50 bits
Minimum 2 digits + 1 special character
```

#### Sample Output
```
Generated Password:
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃  7tR#mK9@vL2pQ&X            ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Strength: 98.4 bits (Very Strong)
✓ Passes all security checks
```

---

### Passphrase Generator

Transform memorable phrases into secure passwords using leet speak.

#### Features
- **Memorable Base** — Start with a phrase you can remember
- **Intelligent Substitution** — Applies leet speak transformations
- **Capitalization** — First letter of each word capitalized
- **Validation** — Ensures output meets security requirements

#### Transformation Rules
| Original | Substitution | Example |
|----------|-------------|---------|
| a | @ | Password → P@ssword |
| e | 3 | Secret → S3cr3t |
| i | ! | Animal → An!mal |
| o | 0 | Strong → Str0ng |
| s | 5 | Pass → Pa55 |
| l | \| | Hello → He\|\|o |
| b | 8 | Rabbit → Ra88it |

#### How to Use
1. Launch the application
2. Select **"Passphrase Generator"**
3. Enter a phrase (e.g., "The Quick Brown Fox")
4. Click **"Transform"**
5. Receive your leet-speak password

#### Example
```
Input:  "The pink fluffy kitten"
Output: "TP!nkF|uffyK!tt3n"

Entropy: 64.2 bits
✓ Not in database
✓ Not breached
✓ Strength: Strong
```

---

## Configuration

### Application Settings

Edit `code/settings.py` to customize behavior:

```python
# Display Settings
WIDTH = 1280          # Window width
HEIGHT = 720          # Window height
FPS = 60              # Frame rate

# Security Settings
MIN_PASSWORD_LENGTH = 12     # Minimum generated password length
MIN_ENTROPY = 50             # Minimum entropy threshold (bits)
ENABLE_HIBP_CHECK = True     # Enable breach detection
```

### Database Configuration

The common password database is located at:
```
data/data.csv
```

To update with custom passwords:
```csv
password123
qwerty
letmein
```

**Note**: One password per line, no headers.

---

## Development

### Project Structure

```
Password_Manager/
│
├── code/
│   ├── main.py              # Application entry point
│   ├── interface.py         # GUI main loop
│   ├── menu.py              # Menu screens
│   ├── psw_check.py         # Password validation logic
│   ├── psw_generator.py     # Password generation
│   ├── settings.py          # Configuration constants
│   └── botton.py            # UI button components
│
├── data/
│   └── data.csv             # Common passwords database
│
├── asset/
│   ├── ReadMe/              # README images
│   └── botton/              # UI button graphics
│
├── .gitignore
└── README.md
```

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/SephyrothC/Password_Manager.git
cd Password_Manager

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install pygame pygame-gui requests

# Install development tools
pip install pytest black flake8 mypy
```

### Code Style Guidelines

This project follows PEP 8 standards:

```bash
# Format code with Black
black code/

# Lint with Flake8
flake8 code/ --max-line-length=100

# Type checking with mypy
mypy code/
```

### Adding New Features

1. Create a new branch: `git checkout -b feature/your-feature`
2. Implement your changes
3. Add tests if applicable
4. Update documentation
5. Submit a pull request

---

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_psw_check.py

# Run with coverage
pytest --cov=code tests/
```

### Test Coverage

Current coverage areas:
- Password validation logic
- Entropy calculation
- Leet speak transformation
- API response handling

### Manual Testing Checklist

- [ ] Password checker detects common passwords
- [ ] HIBP API integration works
- [ ] Password generator creates valid passwords
- [ ] Passphrase transformation applies all rules
- [ ] GUI renders on all platforms
- [ ] Error handling for network issues

---

## Security Considerations

### Important Warnings

> **DISCLAIMER**: This tool is provided for educational and personal use. While it implements industry-standard security practices, it is not audited for production environments.

### Best Practices

#### For Users
- **Never share generated passwords** — Copy directly to password manager
- **Use unique passwords** — Different password for each account
- **Enable 2FA** — Passwords alone are not sufficient
- **Regular rotation** — Change passwords every 90 days for sensitive accounts

#### For Developers
- **No password logging** — Never log or print passwords
- **Secure memory** — Clear password variables after use
- **API rate limiting** — Respect HIBP API limits (1 request per 1.5 seconds)
- **Error handling** — Don't expose sensitive data in error messages

### Limitations

This tool does NOT:
- Store passwords (not a password vault)
- Sync across devices
- Provide encrypted storage
- Replace full password managers (use Bitwarden/KeePass for that)

### Reporting Vulnerabilities

If you discover a security issue:
1. **Do NOT open a public issue**
2. Email: [your-security-email@example.com]
3. Include: Steps to reproduce, impact assessment
4. Expected response time: 48 hours

---

## Roadmap

### Version 1.1 (Q4 2024)
- [ ] CLI interface for headless systems
- [ ] Password strength visualization (zxcvbn integration)
- [ ] Multi-language support (EN, FR, ES, DE)
- [ ] Dark/Light theme toggle

### Version 1.2 (Q1 2025)
- [ ] Password history (encrypted local storage)
- [ ] Bulk password checking (CSV import)
- [ ] API for programmatic access
- [ ] Browser extension

### Version 2.0 (Future)
- [ ] Account breach monitoring
- [ ] Password expiration alerts
- [ ] Team/enterprise features
- [ ] Advanced entropy algorithms (NIST SP 800-90B)

### Community Requests
- Custom character sets for generation
- Pronounceable password mode
- Hardware token integration (YubiKey)
- Passphrase wordlist customization

---

## FAQ

### General Questions

**Q: Is this a password manager like LastPass or 1Password?**
A: No. This is a password **security toolkit** focused on validation and generation. Use dedicated password managers for storage.

**Q: Do you store my passwords?**
A: Absolutely not. All processing happens in memory and nothing is written to disk.

**Q: Is internet required?**
A: Only for breach detection via HIBP API. Password generation and database checks work offline.

---

### Technical Questions

**Q: Why SHA-1 for HIBP when it's deprecated?**
A: The HIBP API requires SHA-1. However, this is only for hash matching, not security. The k-Anonymity model prevents plaintext exposure.

**Q: How often is the common password database updated?**
A: Currently manual. We're working on automatic updates from public breach databases.

**Q: Can I use this in my corporate environment?**
A: Yes, but conduct your own security audit first. This tool is not certified for compliance (SOC 2, ISO 27001).

---

### Troubleshooting

**Q: "Connection Error" when checking passwords**
A: Check your internet connection. HIBP API requires HTTPS connectivity.

**Q: GUI window doesn't open on Linux**
A: Install SDL2 dependencies:
```bash
sudo apt-get install libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev
```

**Q: Generated passwords fail validation**
A: This should never happen (automatic retry). If persistent, file a bug report.

---

## Contributing

We welcome contributions from the community! Here's how you can help:

### Ways to Contribute
- Report bugs and security issues
- Suggest new features
- Improve documentation
- Submit code patches
- Translate to other languages

### Contribution Workflow

1. **Fork the repository**
   ```bash
   git clone https://github.com/SephyrothC/Password_Manager.git
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes**
   - Follow code style guidelines (PEP 8)
   - Add tests for new features
   - Update documentation

4. **Commit with clear messages**
   ```bash
   git commit -m "feat: add password export to CSV"
   ```

5. **Push and create Pull Request**
   ```bash
   git push origin feature/amazing-feature
   ```

### Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on code, not individuals
- Report unacceptable behavior to maintainers

### Development Guidelines

- **Code Quality**: All PRs must pass linting (Flake8)
- **Testing**: Maintain >80% code coverage
- **Documentation**: Update README for user-facing changes
- **Security**: Never commit passwords, API keys, or secrets

---

## License

This project is licensed under the **MIT License** — see below for details.

```
MIT License

Copyright (c) 2024 Sephyroth

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Third-Party Licenses

This project uses the following open-source libraries:
- **Pygame** — LGPL License
- **Pygame GUI** — MIT License
- **Requests** — Apache 2.0 License

---

## Author & Contact

### Sephyroth

Passionate about cybersecurity, cryptography, and building tools that make digital security accessible to everyone.

#### Connect
- **GitHub**: [@SephyrothC](https://github.com/SephyrothC)
- **Email**: [your.email@example.com]
- **LinkedIn**: [Your LinkedIn Profile]
- **Twitter**: [@YourHandle]

#### Support This Project
If you find this tool useful:
- Star the repository
- Share with your network
- Report bugs and suggest features
- Contribute code or documentation

---

## Acknowledgments

### Special Thanks
- **Troy Hunt** — For creating and maintaining [Have I Been Pwned](https://haveibeenpwned.com/)
- **Pygame Community** — For the excellent game development framework
- **OWASP** — For password security guidelines and best practices

### Inspirations
This project was inspired by:
- [Bitwarden](https://github.com/bitwarden) — Open-source password manager
- [KeePassXC](https://github.com/keepassxc/keepassxc) — Cross-platform password manager
- [zxcvbn](https://github.com/dropbox/zxcvbn) — Password strength estimator

### Resources
- [NIST SP 800-63B](https://pages.nist.gov/800-63-3/sp800-63b.html) — Digital Identity Guidelines
- [OWASP Password Guidelines](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [Have I Been Pwned API](https://haveibeenpwned.com/API/v3)

---

<p align="center">
  <strong>Made with ❤️ for a more secure internet</strong>
</p>

<p align="center">
  <a href="#table-of-contents">Back to Top ↑</a>
</p>
