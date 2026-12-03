"""Authenticated encryption for persisted conversation state and contact keys."""

import base64
import hashlib
import hmac

from cryptography.fernet import Fernet, InvalidToken

_STATE_PREFIX = "enc:v1:"
_CONTACT_HASH_PREFIX = "hmac:v1:"


class StateCipher:
    """Encrypt session snapshots and irreversibly hash do-not-contact keys."""

    def __init__(self, key: str) -> None:
        try:
            self._fernet = Fernet(key.encode("ascii"))
        except (ValueError, UnicodeEncodeError) as exc:
            raise ValueError("AGENT_ENCRYPTION_KEY must be a valid Fernet key") from exc
        self._hash_key = base64.urlsafe_b64decode(key.encode("ascii"))

    def encrypt_state_json(self, plaintext: str) -> str:
        """Return a versioned authenticated ciphertext envelope."""
        token = self._fernet.encrypt(plaintext.encode("utf-8")).decode("ascii")
        return _STATE_PREFIX + token

    def decrypt_state_json(self, stored: str) -> str:
        """Decrypt an envelope, passing through plaintext legacy snapshots for migration."""
        if not stored.startswith(_STATE_PREFIX):
            return stored
        token = stored.removeprefix(_STATE_PREFIX)
        try:
            return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")
        except (InvalidToken, UnicodeDecodeError, UnicodeEncodeError) as exc:
            raise ValueError("Could not decrypt persisted session state; check the encryption key") from exc

    def is_encrypted_state(self, stored: str) -> bool:
        """Whether the stored value uses the current encrypted envelope."""
        return stored.startswith(_STATE_PREFIX)

    def hash_contact_key(self, contact_key: str) -> str:
        """Create a stable, keyed digest for a normalized do-not-contact identifier."""
        digest = hmac.new(
            self._hash_key,
            b"agent-core:dnc:v1:" + contact_key.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return _CONTACT_HASH_PREFIX + digest

    def is_hashed_contact_key(self, contact_key: str) -> bool:
        """Whether a do-not-contact identifier uses the current keyed-hash format."""
        return contact_key.startswith(_CONTACT_HASH_PREFIX)
