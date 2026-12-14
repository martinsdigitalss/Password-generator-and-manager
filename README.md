# Password Generator & Manager

A beginner-friendly Python CLI tool (with an optional Tkinter GUI) that generates
cryptographically strong passwords and stores them in an encrypted file.

## Skills demonstrated
- `secrets` — cryptographically secure random password generation
- `string` — character sets (letters, digits, punctuation)
- File I/O — reading/writing the encrypted vault file
- `cryptography` (Fernet + PBKDF2HMAC) — AES encryption with a master-password-derived key

## Installation

```bash
pip install -r requirements.txt
```

## Usage (CLI)

```bash
# Generate a password (random characters — default)
python -m password_manager generate --length 20

# Generate a word-like, meaningless password (easier to read/type)
python -m password_manager generate --mode words --words 3 --separator -
# Example output: nodto-ppepubve-lvugu

# Generate without symbols
python -m password_manager generate --length 16 --no-symbols

# Save a service password to the vault
python -m password_manager save --service github --user alice

# Retrieve a stored password
python -m password_manager get --service github

# List all stored services
python -m password_manager list

# Delete an entry
python -m password_manager delete --service github

# Use a different vault file
python -m password_manager --vault my_vault.enc ...
```

You will be prompted for a master password whenever the vault is read or written.
The master password is never stored on disk — only a random salt is saved, which is
combined with your master password to derive the encryption key.

## Usage (GUI — stretch goal)

```bash
python -m password_manager --gui
```

The GUI has two tabs:
- **Generator**: generate and copy strong passwords.
- **Vault**: save, retrieve, list, and delete service entries (master password prompted per action).

## How encryption works

1. A random 16-byte salt is generated for each vault write.
2. The master password + salt are run through PBKDF2-HMAC-SHA256 (480,000 iterations)
   to derive a 32-byte key.
3. The key is used with Fernet (AES-128 in CBC mode with HMAC authentication) to
   encrypt the entire vault (a JSON map of service → {username, password}).
4. The salt + encrypted token are base64-encoded and written to the vault file.

## Security notes

- This is a learning project suitable for personal, local use.
- The vault file is encrypted, but do not lose your master password — there is no
  recovery mechanism.
- Passwords are held in memory while the program runs; they are not scrubbed from
  RAM on exit.
- For production use, consider a battle-tested password manager instead.
