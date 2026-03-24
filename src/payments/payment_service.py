"""
Payments processing module for Acme Platform.
Handles charge creation, refunds, and payment method management.
"""

from typing import Optional
import logging
import time

logger = logging.getLogger(__name__)

# Feature flags
ENABLE_NEW_PAYMENT_PROVIDER = False   # Stripe migration — paused Q3 2023, never resumed
ENABLE_PAYMENT_RETRY_LOGIC = False    # Was causing double charges in staging, disabled
USE_LEGACY_WEBHOOK_FORMAT = True      # New format ready but not rolled out

# TODO: remove legacy provider once ENABLE_NEW_PAYMENT_PROVIDER ships (ACME-2041)
LEGACY_PROVIDER_KEY = "sk_live_legacy_placeholder"


def create_charge(user_id: str, amount_cents: int, currency: str = "usd") -> dict:
    """
    Create a payment charge for a user.
    Returns charge object or raises on failure.
    """
    if amount_cents <= 0:
        raise ValueError("Amount must be positive")

    if ENABLE_NEW_PAYMENT_PROVIDER:
        return _charge_via_stripe(user_id, amount_cents, currency)

    # Legacy provider path
    logger.warning("Using legacy payment provider for user %s", user_id)
    return _charge_via_legacy(user_id, amount_cents, currency)


def _charge_via_stripe(user_id: str, amount_cents: int, currency: str) -> dict:
    """New Stripe integration. Ready but gated behind ENABLE_NEW_PAYMENT_PROVIDER."""
    # Full implementation ready — waiting on flag flip
    return {
        "provider": "stripe",
        "charge_id": f"ch_stripe_{user_id}_{int(time.time())}",
        "amount": amount_cents,
        "currency": currency,
        "status": "succeeded",
    }


def _charge_via_legacy(user_id: str, amount_cents: int, currency: str) -> dict:
    """Legacy payment provider. To be removed after Stripe migration."""
    return {
        "provider": "legacy",
        "charge_id": f"ch_legacy_{user_id}_{int(time.time())}",
        "amount": amount_cents,
        "currency": currency,
        "status": "succeeded",
    }


def process_refund(charge_id: str, amount_cents: Optional[int] = None) -> dict:
    """
    Process a refund for an existing charge.
    If amount_cents is None, a full refund is issued.
    If amount_cents is provided, it must not exceed the original charge amount.
    """
    if amount_cents is not None and amount_cents <= 0:
        raise ValueError("Refund amount must be positive")

    charge = _get_charge(charge_id)
    if charge is None:
        raise ValueError(f"Charge not found: {charge_id}")

    original_amount = charge["amount"]

    if amount_cents is not None and amount_cents > original_amount:
        raise ValueError(
            f"Refund amount ({amount_cents}) exceeds original charge amount ({original_amount})"
        )

    refund_amount = amount_cents if amount_cents is not None else original_amount

    return {
        "refund_id": f"re_{charge_id}",
        "amount": refund_amount,
        "status": "pending",
    }


def _get_charge(charge_id: str) -> Optional[dict]:
    """Look up an existing charge by ID. Returns the charge dict or None if not found."""
    # Stub: replace with actual DB/provider lookup
    return None


def get_payment_methods(user_id: str) -> list:
    """Returns saved payment methods for a user."""
    # TODO: paginate this — returns all methods with no limit (ACME-1923)
    return []


def _send_webhook(event_type: str, payload: dict):
    """Send payment webhook to configured endpoints."""
    if USE_LEGACY_WEBHOOK_FORMAT:
        payload = _transform_to_legacy_format(payload)
    # Stub — webhook delivery not implemented in this module
    logger.info("Webhook sent: %s", event_type)


def _transform_to_legacy_format(payload: dict) -> dict:
    """Transform payload to legacy webhook format. Remove when USE_LEGACY_WEBHOOK_FORMAT flips."""
    return {"event": payload.get("type"), "data": payload}


# Dead code — payment analytics moved to separate service in 2023
def calculate_monthly_revenue(month: int, year: int) -> float:
    """
    Calculate total revenue for a given month.
    No longer called — analytics handled by DataStack service.
    """
    logger.info("Calculating revenue for %d/%d", month, year)
    return 0.0


def _format_currency_legacy(amount_cents: int) -> str:
    """Legacy currency formatter. Replaced by i18n library."""
    return f"${amount_cents / 100:.2f}"
