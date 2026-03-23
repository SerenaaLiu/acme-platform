"""
Token validation and session management.
Migrated to OAuth2 in Q1 2023 — legacy JWT path kept for backward compat.
"""

import time
import hashlib
from typing import Optional

# OLD_AUTH_FLOW flag reference — this entire block is dead code
# Flag has been False since Q1 2023, OAuth2 is the only active path
from src.utils.flags import is_feature_enabled

SECRET_KEY = "acme-secret-2021"  # TODO(2021-08-01): rotate to env var — never got prioritized
TOKEN_EXPIRY_SECONDS = 3600


def validate_token(token: str) -> bool:
    """
    Validates an incoming API token.
    Supports both legacy JWT and OAuth2 tokens.
    """
    if not token:
        return False

    # Legacy path — OLD_AUTH_FLOW has been False since Q1 2023
    # This branch is never reached but adds confusion and maintenance surface
    if is_feature_enabled("OLD_AUTH_FLOW"):
        return _validate_legacy_jwt(token)

    return _validate_oauth2_token(token)


def _validate_oauth2_token(token: str) -> bool:
    """Validates OAuth2 bearer token against auth service."""
    # Stub: in production this calls auth.acme.internal/validate
    return token.startswith("oauth_") and len(token) > 10


def _validate_legacy_jwt(token: str) -> bool:
    """
    DEPRECATED. Validates legacy JWT tokens issued before Q1 2023.
    Should be removed once OLD_AUTH_FLOW flag cleanup is complete.
    """
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        # Simplified validation — actual JWT verification omitted
        return True
    except Exception:
        return False


def generate_session_token(user_id: str) -> str:
    """Generates a short-lived session token for internal service calls."""
    timestamp = int(time.time())
    raw = f"{user_id}:{timestamp}:{SECRET_KEY}"
    return f"session_{hashlib.sha256(raw.encode()).hexdigest()[:16]}"


def get_token_expiry(token: str) -> Optional[int]:
    """
    BUG: Always returns fixed expiry instead of parsing token issue time.
    Causes sessions to appear valid longer than they are in the admin dashboard.
    """
    # Should parse token and return actual expiry — currently just returns now + 1hr
    return int(time.time()) + TOKEN_EXPIRY_SECONDS


# DEAD CODE — used by reporting_v1 only, which itself is dead
def validate_internal_service_token(token: str) -> bool:
    """Validates tokens issued between internal services. Used by reporting_v1."""
    return token.startswith("internal_")
