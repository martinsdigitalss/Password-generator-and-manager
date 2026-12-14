"""Encrypted vault for storing passwords.

Uses the ``cryptography`` library:
  * ``Fernet`` for symmetric (secret-key) encryption.
  * ``PBKDF2HMAC`` to derive a strong encryption key from a master password.

The vault is a single JSON file whose contents are entirely encrypted. The
master password is never stored on disk - only a random salt is stored, which
is used together with the master password to derive the key each time.
"""

import base64
import json
import os

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# PBKDF2 iteration count. Higher = slower to brute-force, but slower to
# derive the key. 480,000 follows OWASP recommendations for SHA-256 (2024).
PBKDF2_ITERATIONS = 480_000
SALT_SIZE = 16  # bytes


class VaultError(Exception):
    """Raised when vault operations fail (e.g. wrong master password)."""


class Vault:
    """An encrypted key-value store of service -> {username, password}."""

    def __init__(self, vault_file):
        self.vault_file = vault_file

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _derive_key(self, master_password, salt):
        """Derive a Fernet-compatible key from a master password + salt."""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))
        return key

    def _encrypt(self, master_password, data):
        """Encrypt a Python object and return a single base64 string."""
        salt = os.urandom(SALT_SIZE)
        key = self._derive_key(master_password, salt)
        fernet = Fernet(key)
        plaintext = json.dumps(data).encode("utf-8")
        token = fernet.encrypt(plaintext)
        # Store salt + token together so we can re-derive the key later.
        return base64.b64encode(salt + token).decode("utf-8")

    def _decrypt(self, master_password, encoded):
        """Decrypt a base64-encoded vault blob back into a Python object."""
        try:
            decoded = base64.b64decode(encoded)
            salt = decoded[:SALT_SIZE]
            token = decoded[SALT_SIZE:]
            key = self._derive_key(master_password, salt)
            fernet = Fernet(key)
            plaintext = fernet.decrypt(token)
            return json.loads(plaintext.decode("utf-8"))
        except Exception as exc:  # wrong password, corrupted file, etc.
            raise VaultError(
                "Failed to decrypt vault (wrong master password or corrupt file)."
            ) from exc

    def _load_raw(self):
        """Read the raw encrypted string from disk, or None if missing."""
        if not os.path.exists(self.vault_file):
            return None
        with open(self.vault_file, "r", encoding="utf-8") as fh:
            return fh.read().strip() or None

    def _save_raw(self, encoded):
        """Write the encrypted string to disk."""
        with open(self.vault_file, "w", encoding="utf-8") as fh:
            fh.write(encoded)

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def load(self, master_password):
        """Return the full dict of {service: {username, password}}."""
        raw = self._load_raw()
        if raw is None:
            return {}
        return self._decrypt(master_password, raw)

    def save(self, master_password, entries):
        """Encrypt and persist the full entries dict."""
        encoded = self._encrypt(master_password, entries)
        self._save_raw(encoded)

    def add_entry(self, master_password, service, username, password):
        """Add or update a single service entry."""
        entries = self.load(master_password)
        entries[service] = {"username": username, "password": password}
        self.save(master_password, entries)

    def get_entry(self, master_password, service):
        """Return {username, password} for a service, or None if absent."""
        entries = self.load(master_password)
        return entries.get(service)

    def list_services(self, master_password):
        """Return a sorted list of services stored in the vault."""
        entries = self.load(master_password)
        return sorted(entries.keys())

    def delete_entry(self, master_password, service):
        """Delete a service entry. Returns True if something was removed."""
        entries = self.load(master_password)
        if service not in entries:
            return False
        del entries[service]
        self.save(master_password, entries)
        return True
