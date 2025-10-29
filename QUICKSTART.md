# Quick Start Guide

Get up and running with the Password Manager in 5 minutes.

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/SephyrothC/Password_Manager.git
cd Password_Manager
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment (Optional)

```bash
# Copy example environment file
cp .env.example .env

# Edit .env if needed (optional)
# Most users can use defaults
```

## First Use

### Create Your First Account

```bash
# Create a new user
python -m src.cli.main user create

# You'll be prompted for:
# - Username (e.g., "john")
# - Master password (choose a strong one!)
```

**Important**: Your master password cannot be recovered if lost!

### Login to Your Vault

```bash
python -m src.cli.main login

# Enter your username and master password
```

### Add Your First Password

```bash
# Add a password manually
python -m src.cli.main add

# You'll be prompted for:
# - Website (e.g., "github.com")
# - Username (e.g., "john@example.com")
# - Password (or press Enter to generate one)
# - Category (optional, e.g., "work")
# - Notes (optional)
```

### Or Generate a Secure Password

```bash
# Generate a 16-character password
python -m src.cli.main add --website github.com --username john@example.com --generate
```

### List All Passwords

```bash
python -m src.cli.main list
```

### Retrieve a Password

```bash
# List to get the entry ID
python -m src.cli.main list

# Get specific password (replace ID)
python -m src.cli.main get <entry-id>

# It will copy to your clipboard automatically!
```

### Logout When Done

```bash
python -m src.cli.main logout

# Your vault will auto-lock after 5 minutes of inactivity
```

## Common Commands

```bash
# User Management
python -m src.cli.main user create          # Create new account

# Session
python -m src.cli.main login                # Login
python -m src.cli.main logout               # Logout

# Password Operations
python -m src.cli.main add                  # Add password
python -m src.cli.main list                 # List all
python -m src.cli.main get <id>             # Get password
python -m src.cli.main update <id>          # Update password
python -m src.cli.main delete <id>          # Delete password
python -m src.cli.main list --search github # Search passwords

# Password Utilities
python -m src.cli.main generate             # Generate password
python -m src.cli.main check <password>     # Check strength
python -m src.cli.main passphrase "phrase"  # Leet-speak transform

# Help
python -m src.cli.main --help               # Main help
python -m src.cli.main add --help           # Command help
```

## Example Workflow

```bash
# 1. Create account
python -m src.cli.main user create
# Username: alice
# Master password: MyStr0ng!MasterP@ss2024

# 2. Login
python -m src.cli.main login
# Username: alice
# Master password: MyStr0ng!MasterP@ss2024
# ✓ Login successful!

# 3. Add some passwords
python -m src.cli.main add --website github.com --username alice@example.com --generate
python -m src.cli.main add --website gmail.com --username alice@example.com --generate
python -m src.cli.main add --website work-vpn.com --username alice --category work

# 4. List passwords
python -m src.cli.main list
# 🔑 github.com
#    ID: abc123...
#    Username: alice@example.com
#    ...

# 5. Get a password when needed
python -m src.cli.main get abc123
# ✓ Password copied to clipboard

# 6. Logout when done
python -m src.cli.main logout
# ✓ Logged out successfully
```

## Tips

### Generate Strong Passwords

```bash
# Different lengths
python -m src.cli.main generate --length 20

# Generate multiple
python -m src.cli.main generate --count 5
```

### Search Your Passwords

```bash
# Search by website or username
python -m src.cli.main list --search github
python -m src.cli.main list --search alice
```

### Check Password Strength

```bash
# Check if a password is secure
python -m src.cli.main check "MyPassword123"

# It will show:
# - Entropy (bits)
# - Character composition
# - HIBP breach check
# - Common password check
```

### Create Memorable Passwords

```bash
# Transform a phrase into a password
python -m src.cli.main passphrase "I love programming in Python"
# Output: ILov3Progr@mm!ngInPython
```

### Organize with Categories

```bash
# Add category when creating
python -m src.cli.main add --category work
python -m src.cli.main add --category personal
python -m src.cli.main add --category banking

# List by category
python -m src.cli.main list --category work
```

## Security Best Practices

1. **Choose a Strong Master Password**
   - At least 16 characters
   - Mix uppercase, lowercase, numbers, symbols
   - Not used anywhere else
   - Not based on personal information

2. **Lock Your Vault**
   - Always logout when done
   - Vault auto-locks after 5 minutes

3. **Use Full Disk Encryption**
   - Enable BitLocker (Windows)
   - Enable FileVault (macOS)
   - Use LUKS (Linux)

4. **Backup Your Database**
   ```bash
   # Backup the database file
   cp passwords.db passwords.backup.db

   # Store on encrypted external drive
   ```

5. **Keep Software Updated**
   ```bash
   # Update regularly
   git pull
   pip install -r requirements.txt --upgrade
   ```

## Troubleshooting

### "Database locked" error
The database is in use. Close other instances of the password manager.

### "Vault is locked" error
Your session expired. Login again:
```bash
python -m src.cli.main login
```

### "Invalid username or password"
Check your credentials. After 5 failed attempts, account locks for 15 minutes.

### Forgot Master Password
Unfortunately, there's no recovery. You'll need to:
1. Delete passwords.db
2. Create a new account
3. Re-enter all passwords

**Lesson**: Back up your master password securely!

## Next Steps

- Read full documentation: [README.md](README.md)
- Learn about architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Understand security: [docs/SECURITY.md](docs/SECURITY.md)
- Contribute: [CONTRIBUTING.md](CONTRIBUTING.md)

## Getting Help

- Run `python -m src.cli.main --help`
- Check [README.md](README.md) for detailed documentation
- Open an issue on GitHub
- Email: your.email@example.com

---

**Welcome to secure password management!** 🔐
