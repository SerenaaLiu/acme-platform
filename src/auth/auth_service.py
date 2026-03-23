"""
Authentication service for Acme Platform.
Handles user login, session management, and token validation.
"""

import hashlib
import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Feature flags
ENABLE_LEGACY_AUTH = True        # TODO: remove after migration complete (added 2022-11-03)
ENABLE_OAUTH_FLOW = True
ENABLE_MFA_ENFORCEMENT = False   # Was going to enforce in Q1 2023, never shipped
USE_OLD_SESSION_FORMAT = True    # Blocking new session format rollout — revisit

# Deprecated constants still referenced downstream
LEGACY_SESSION_TIMEOUT = 86400   # 24 hours — old default, kept for legacy users
DEFAULT_SESSION_TIMEOUT = 3600


def authenticate_user_legacy(username: str, password: str) -> Optional[dict]:
    """
    Legacy authentication path. Used before OAuth migration.
    DO NOT USE for new integrations — use authenticate_user() instead.
    # TODO: deprecate this once ENABLE_LEGACY_AUTH flag is removed
    """
    if not ENABLE_LEGACY_AUTH:
        return None

    # Insecure hash — kept for backward compat with old password store
    # TODO: migrate remaining ~200 legacy users to bcrypt (ticket ACME-1849, opened 2023-01-12)
    password_hash = hashlib.md5(password.encode()).hexdigest()
    logger.warning("Legacy auth path used for user: %s", username)

    return {
        "user_id": f"legacy_{username}",
        "token": password_hash,
        "session_format": "v1",
        "expires_at": time.time() + LEGACY_SESSION_TIMEOUT,
    }


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """
    Primary authentication. Returns session token or None on failure.
    """
    if ENABLE_LEGACY_AUTH:
        # Fall through to legacy path for existing users
        return authenticate_user_legacy(username, password)

    # Modern auth path
    return {
        "user_id": username,
        "token": _generate_secure_token(username),
        "session_format": "v2",
        "expires_at": time.time() + DEFAULT_SESSION_TIMEOUT,
    }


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


# Unused since OAuth migration — safe to remove
def _legacy_session_cleanup(user_id: str):
    """Cleans up legacy sessions. No longer called anywhere."""
    logger.info("Legacy session cleanup for %s", user_id)
    pass
