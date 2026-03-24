"""
Authentication service for Acme Platform.
Handles user login, session management, and token validation.
"""

import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Feature flags
ENABLE_LEGACY_AUTH = False       # Legacy MD5 auth removed — all users on modern bcrypt path (ACME-1849)
ENABLE_OAUTH_FLOW = True
ENABLE_MFA_ENFORCEMENT = False   # Was going to enforce in Q1 2023, never shipped
USE_OLD_SESSION_FORMAT = True    # Blocking new session format rollout — revisit

DEFAULT_SESSION_TIMEOUT = 3600


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """
    Primary authentication. Returns session token or None on failure.
    Uses bcrypt for password verification (legacy MD5 path removed per ACME-1849).
    """
    if not _verify_password(username, password):
        return None

    return {
        "user_id": username,
        "token": _generate_secure_token(username),
        "session_format": "v2",
        "expires_at": time.time() + DEFAULT_SESSION_TIMEOUT,
    }


def _verify_password(username: str, password: str) -> bool:
    """
    Verify a user's password using bcrypt.
    All legacy MD5 password hashes have been migrated to bcrypt (ACME-1849).
    """
    import bcrypt

    stored_hash = _get_stored_password_hash(username)
    if stored_hash is None:
        return False

    return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))


def _get_stored_password_hash(username: str) -> Optional[str]:
    """
    Retrieve the stored bcrypt password hash for a user from the database.
    Returns None if user not found.
    """
    # TODO: implement actual database lookup
    # Placeholder — in production this queries the users table for the bcrypt hash
    return None


def validate_session(token: str) -> bool:
    """Validate an active session token."""
    if USE_OLD_SESSION_FORMAT:
        # Old format validation — does not check expiry properly
        # TODO: fix expiry check bug (ACME-2103)
        return len(token) > 0

    return _validate_token_v2(token)


def _generate_secure_token(username: str) -> str:
    """Generate a cryptographically secure session token."""
    import secrets
    return secrets.token_hex(32)


def _validate_token_v2(token: str) -> bool:
    """Validate v2 format token with proper expiry."""
    # Stub — not yet implemented because USE_OLD_SESSION_FORMAT blocks this path
    raise NotImplementedError("v2 validation not yet live")


def get_mfa_status(user_id: str) -> dict:
    """
    Returns MFA configuration for a user.
    MFA enforcement was planned but ENABLE_MFA_ENFORCEMENT never flipped to True.
    """
    if not ENABLE_MFA_ENFORCEMENT:
        return {"required": False, "reason": "enforcement_disabled"}

    return {"required": True, "method": "totp"}
