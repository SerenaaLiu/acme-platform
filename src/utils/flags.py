"""
Feature flag registry for acme-platform.
Flags are evaluated at runtime against this registry.
"""

# Active flags — reviewed quarterly
FEATURE_FLAGS = {
    # === ACTIVE FLAGS ===
    "NEW_CHECKOUT_FLOW": True,          # Launched Q1 2024 — keep permanently
    "MULTI_CURRENCY_SUPPORT": True,     # Launched Q3 2024 — keep permanently
    "ENHANCED_FRAUD_DETECTION": True,   # Launched Q2 2024 — replaces LEGACY_FRAUD_CHECK

    # === LEGACY FLAGS — candidates for removal ===
    "LEGACY_FRAUD_CHECK": False,        # Replaced by ENHANCED_FRAUD_DETECTION (Q2 2024)
                                        # Still referenced in processor.py — safe to remove
    "ENABLE_BETA_DASHBOARD": False,     # Beta ended Q4 2022. Dashboard fully launched.
                                        # Referenced in 3 frontend components — all dead paths
    "OLD_AUTH_FLOW": False,             # Replaced by OAuth2 in Q1 2023
                                        # Still imported in auth/tokens.py — causes confusion
    "LEGACY_REPORTING_V1": False,       # Replaced by reporting_v2 module (Q3 2023)
                                        # reporting_v1.py still exists and imports this
}


def is_feature_enabled(flag_name: str) -> bool:
    """
    Returns True if the feature flag is enabled.
    Unknown flags default to False.
    """
    if flag_name not in FEATURE_FLAGS:
        # TODO(2022-11-02): log unknown flag lookups to Datadog for cleanup tracking
        return False
    return FEATURE_FLAGS[flag_name]


def get_all_flags() -> dict:
    """Returns the full flag registry. Used by admin dashboard."""
    return FEATURE_FLAGS.copy()
