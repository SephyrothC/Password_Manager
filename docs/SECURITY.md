# Security Documentation

## Overview

This document details the security architecture, cryptographic implementations, and threat model of the Password Manager.

## Table of Contents

- [Cryptographic Standards](#cryptographic-standards)
- [Encryption Implementation](#encryption-implementation)
- [Key Derivation](#key-derivation)
- [Threat Model](#threat-model)
- [Security Features](#security-features)
- [Attack Mitigation](#attack-mitigation)
- [Security Audit](#security-audit)
- [Best Practices](#best-practices)

---

## Cryptographic Standards

### Encryption Algorithm: AES-256-GCM

**Algorithm**: Advanced Encryption Standard (AES) with 256-bit key
**Mode**: Galois/Counter Mode (GCM)
**Library**: Python `cryptography` (FIPS-compliant)

**Why AES-256-GCM?**
- **Confidentiality**: 256-bit key provides quantum-resistant security
- **Integrity**: GCM provides authentication via authentication tag
- **Performance**: Hardware-accelerated on modern CPUs
- **Standards**: NIST-approved, widely audited

**Security Properties**:
- **Key Size**: 256 bits (32 bytes)
- **Nonce Size**: 96 bits (12 bytes) - recommended for GCM
- **Tag Size**: 128 bits (16 bytes) - full authentication strength
- **Block Size**: 128 bits

### Key Derivation: PBKDF2-HMAC-SHA256

**Algorithm**: Password-Based Key Derivation Function 2
**PRF**: HMAC-SHA256
**Iterations**: 200,000 (configurable, minimum 100,000)

**Why PBKDF2?**
- **Standardized**: NIST SP 800-132
- **Mature**: Well-understood and widely implemented
- **Tunable**: Iteration count can be adjusted for security/performance
- **Resistant**: Protects against brute-force attacks

**Parameters**:
- **Salt Size**: 256 bits (32 bytes)
- **Output Length**: 256 bits (32 bytes for AES-256)
- **Iterations**: 200,000 (increases computational cost)

**Alternative Considered**: Argon2id
- More memory-hard than PBKDF2
- Better GPU resistance
- May be implemented in future versions

### Random Number Generation

**Source**: OS-level CSPRNG via `secrets` module
- **Linux**: `/dev/urandom`
- **Windows**: `CryptGenRandom()`
- **macOS**: `/dev/random`

**Never Used**: Python's `random` module (predictable PRNG)

---

## Encryption Implementation

### Password Encryption Flow

```
┌──────────────────────────────────────────────────────────┐
│                    Master Password                        │
└─────────────────────┬────────────────────────────────────┘
                      │
                      ▼
          ┌───────────────────────┐
          │   Generate Salt (32B)  │
          │   (Unique per entry)   │
          └───────────┬────────────┘
                      │
                      ▼
          ┌───────────────────────┐
          │  PBKDF2-HMAC-SHA256   │
          │  (200,000 iterations)  │
          └───────────┬────────────┘
                      │
                      ▼
          ┌───────────────────────┐
          │  Encryption Key (32B)  │
          └───────────┬────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
        ▼                           ▼
┌──────────────┐          ┌──────────────┐
│ Generate     │          │  Plaintext   │
│ Nonce (12B)  │          │  Password    │
└──────┬───────┘          └──────┬───────┘
       │                         │
       └─────────┬───────────────┘
                 │
                 ▼
       ┌─────────────────┐
       │  AES-256-GCM    │
       │   Encryption    │
       └─────────┬───────┘
                 │
     ┌───────────┴───────────┐
     │                       │
     ▼                       ▼
┌──────────┐         ┌──────────────┐
│Ciphertext│         │  Tag (16B)   │
│          │         │(Authentica...│
└──────────┘         └──────────────┘
```

### Decryption Flow

```
Database Entry
    │
    ├─→ Encrypted Password (ciphertext)
    ├─→ Salt (32 bytes)
    ├─→ Nonce (12 bytes)
    └─→ Tag (16 bytes)
         │
         ▼
    Master Password
         │
         ▼
    PBKDF2 (with stored salt)
         │
         ▼
    Encryption Key
         │
         ▼
    AES-256-GCM Decrypt
    (verifies tag automatically)
         │
         ├─→ SUCCESS: Return plaintext
         └─→ FAILURE: Raise DecryptionError
             (wrong key or tampered data)
```

### Code Example

```python
# Encryption
def encrypt(plaintext: str, master_password: str) -> EncryptedData:
    # 1. Derive key from master password
    key, salt = kdf.derive_key(master_password)

    # 2. Generate unique nonce
    nonce = os.urandom(12)

    # 3. Create AES-256-GCM cipher
    cipher = Cipher(
        algorithms.AES(key),
        modes.GCM(nonce),
        backend=default_backend()
    )

    # 4. Encrypt
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(plaintext.encode()) + encryptor.finalize()
    tag = encryptor.tag

    return EncryptedData(ciphertext, nonce, tag, salt)
```

---

## Key Derivation

### Master Password → Encryption Key

**Process**:
1. User provides master password
2. Generate random 256-bit salt (or use stored salt)
3. Apply PBKDF2-HMAC-SHA256 with 200,000 iterations
4. Output: 256-bit encryption key

**Security Properties**:
- **Unique salt per user**: No rainbow table attacks
- **High iteration count**: Slows down brute-force attempts
- **Deterministic**: Same password + salt = same key

**Time Cost Analysis**:
- 200,000 iterations ≈ 0.2 seconds on modern CPU
- Attacker testing 1 billion passwords:
  - With PBKDF2: 200,000 × 10⁹ = 6.3 years
  - With plain SHA-256: ~30 seconds

### Salt Management

**Salt Storage**:
- Stored in plaintext alongside ciphertext
- Not secret, only needs to be unique
- Never reused across different passwords

**Salt Generation**:
```python
salt = secrets.token_bytes(32)  # 256 bits of entropy
```

### Nonce Management

**Nonce Properties**:
- **Must be unique** for each encryption with same key
- **12 bytes** (96 bits) for GCM mode
- **Never reused** (critical security requirement)

**Nonce Generation**:
```python
nonce = secrets.token_bytes(12)  # Random nonce per encryption
```

**Why Random Nonces?**
- Simpler than counter-based nonces
- No state to maintain
- 96-bit space = 2⁹⁶ possible values (collision-resistant)

---

## Threat Model

### In-Scope Threats

#### 1. Database Compromise
**Threat**: Attacker gains access to the SQLite/PostgreSQL database

**Mitigations**:
- All passwords encrypted with AES-256-GCM
- Master password never stored (only PBKDF2 hash)
- Unique salt per entry prevents bulk decryption
- High PBKDF2 iteration count slows brute-force

**Result**: Attacker must brute-force master password

#### 2. Network Interception
**Threat**: MITM attack on HIBP API calls

**Mitigations**:
- HIBP uses k-Anonymity model (only 5-char hash prefix sent)
- HTTPS enforced for API calls
- Even if intercepted, attacker learns nothing about full password

#### 3. Memory Dump
**Threat**: Attacker dumps process memory while vault is unlocked

**Mitigations**:
- Session timeout (default 5 minutes)
- Master key cleared on lock
- Python garbage collection eventually clears plaintexts

**Limitations**: Cannot fully protect against memory access attacks

#### 4. Brute-Force Authentication
**Threat**: Attacker tries many master passwords

**Mitigations**:
- Rate limiting: max 5 attempts before 15-minute lock
- PBKDF2 makes each attempt slow (~0.2 seconds)
- Account lockout persists across restarts

#### 5. Weak Master Password
**Threat**: User chooses easily guessable master password

**Mitigations**:
- Master password validation (entropy, common passwords)
- Minimum 8 characters required
- Warnings for weak passwords

### Out-of-Scope Threats

#### 1. Physical Access to Unlocked Machine
**Why**: No defense against legitimate user being compromised

#### 2. Keyloggers / Malware
**Why**: If attacker can run code on user's machine, game over

#### 3. Side-Channel Attacks
**Why**: Timing attacks, power analysis out of scope for Python application

#### 4. Quantum Computing
**Why**: AES-256 provides quantum resistance, PBKDF2 would need upgrading

---

## Security Features

### 1. Authenticated Encryption

**Feature**: AES-GCM provides both confidentiality and integrity

**Benefit**:
- Detects tampering (tag verification)
- Prevents ciphertext manipulation attacks
- No padding oracle vulnerabilities

### 2. Session Management

**Features**:
- Auto-lock after 5 minutes of inactivity
- Explicit lock on logout
- Master key cleared from memory on lock

**Benefit**: Limits exposure window

### 3. Account Lockout

**Features**:
- Max 5 failed login attempts
- 15-minute lockout period
- Counter persists across restarts

**Benefit**: Prevents automated brute-force

### 4. Password Validation

**Features**:
- Entropy calculation (Shannon entropy)
- Common password database (10,000+ passwords)
- HIBP API integration (770M+ breached passwords)
- Character composition analysis

**Benefit**: Helps users create strong passwords

### 5. Secure Random Generation

**Features**:
- Uses OS CSPRNG (`secrets` module)
- Never uses predictable `random` module
- Sufficient entropy for all operations

**Benefit**: Unpredictable keys, salts, nonces

### 6. Logging with Sensitive Data Filtering

**Features**:
- Automatic redaction of passwords, keys, tokens
- Structured logging for audit trail
- Configurable log levels

**Benefit**: Prevents credential leakage in logs

---

## Attack Mitigation

### Password Cracking

**Attack**: Offline brute-force of master password hash

**Defense Layers**:
1. PBKDF2 with 200,000 iterations (computational cost)
2. 256-bit salt (no rainbow tables)
3. Strong master password policy

**Time to Crack**:
| Password Strength    | Entropy | Time to Crack (200k iter) |
|---------------------|---------|---------------------------|
| "password123"        | ~40 bits| Minutes                   |
| "MyP@ssw0rd2024"     | ~60 bits| Years                     |
| "correct-horse-bat..." | ~80 bits| Centuries                 |

### Ciphertext Manipulation

**Attack**: Modify encrypted password in database

**Defense**: GCM authentication tag

**Result**: Decryption fails immediately, no information leaked

### Replay Attacks

**Attack**: Reuse old encrypted password

**Defense**: Each entry has unique salt/nonce

**Result**: Not applicable (stateless design)

### Timing Attacks

**Attack**: Measure password verification time to guess password

**Defense**: `hmac.compare_digest()` for constant-time comparison

**Limitation**: PBKDF2 time varies slightly (acceptable)

---

## Security Audit

### Cryptographic Dependencies

| Library        | Version  | Security Notes                     |
|----------------|----------|------------------------------------|
| cryptography   | ≥41.0.0  | FIPS-compliant, actively audited   |
| requests       | ≥2.31.0  | HTTPS enforcement                  |

### Known Limitations

1. **Python Memory Management**
   - Cannot reliably wipe memory (no `memzero`)
   - Mitigation: Session timeout, lock on idle

2. **No Hardware Security Module**
   - Master key not protected by hardware
   - Future: Add YubiKey/TPM support

3. **No Multi-Factor Authentication**
   - Only master password required
   - Future: Add TOTP support

4. **Database Not Encrypted at Rest**
   - SQLite file readable with correct master password
   - Mitigation: All passwords encrypted individually

### Security Testing Recommendations

```bash
# Dependency scanning
safety check
bandit -r src/

# Fuzz testing
# (Not yet implemented)

# Penetration testing
# Recommended: Hire external auditor
```

---

## Best Practices

### For Users

1. **Choose a Strong Master Password**
   - At least 16 characters
   - Mix of uppercase, lowercase, numbers, symbols
   - Not found in breaches (checked via HIBP)

2. **Lock the Vault When Not in Use**
   - Auto-locks after 5 minutes
   - Manually lock: `password-manager logout`

3. **Keep Software Updated**
   - Security updates released regularly
   - `pip install --upgrade password-manager`

4. **Backup Your Database**
   - Export vault before major changes
   - Store backup encrypted on separate device

5. **Use Full Disk Encryption**
   - Protects database file at rest
   - BitLocker, FileVault, LUKS recommended

### For Developers

1. **Never Log Sensitive Data**
   - Use `SensitiveDataFilter` for all loggers
   - No passwords in error messages

2. **Validate All User Input**
   - Use validators before database writes
   - Sanitize for SQL injection (SQLAlchemy does this)

3. **Update Dependencies Regularly**
   - Monitor `cryptography` security advisories
   - Run `safety check` in CI/CD

4. **Write Security Tests**
   - Test encryption/decryption roundtrips
   - Test authentication failure paths
   - Test input validation

5. **Follow Principle of Least Privilege**
   - Database should not be world-readable
   - Log files should be restricted

---

## Reporting Security Vulnerabilities

**DO NOT** open public GitHub issues for security vulnerabilities.

**Instead**:
1. Email: [security-email@example.com]
2. Include: Steps to reproduce, impact assessment
3. Expected response time: 48 hours
4. Disclosure: Coordinated disclosure after fix

---

## Compliance

### Standards Followed

- **NIST SP 800-63B**: Digital Identity Guidelines (password requirements)
- **NIST SP 800-132**: Password-Based Key Derivation (PBKDF2)
- **FIPS 140-2**: Cryptographic modules (via `cryptography` library)
- **OWASP**: Password storage cheat sheet

### Audit Logs

Currently not implemented. Future feature:
- Log all vault operations
- Tamper-proof audit trail
- Compliance reporting

---

## Future Security Enhancements

1. **Argon2id Key Derivation**
   - More memory-hard than PBKDF2
   - Better GPU resistance

2. **Hardware Token Support**
   - YubiKey for 2FA
   - TPM for key storage

3. **Zero-Knowledge Architecture**
   - Server never sees plaintext
   - End-to-end encryption for sync

4. **Formal Security Audit**
   - Third-party penetration testing
   - Cryptographic review

5. **Security Key Rotation**
   - Periodic master key rederivation
   - Re-encrypt all entries

---

**Last Updated**: 2024-10-29
**Version**: 1.0.0
**Security Contact**: [your-security-email@example.com]
