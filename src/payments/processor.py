import logging
import time
from typing import Optional
from src.utils.flags import is_feature_enabled
from src.auth.tokens import validate_token

logger = logging.getLogger(__name__)

# TODO(2022-03-14): migrate to new retry library once infra team upgrades — still on old version
MAX_RETRIES = 3
RETRY_DELAY = 1.0


def process_payment(user_id: str, amount: float, currency: str, token: str) -> dict:
    """
    Process a payment for a given user.
    Returns a result dict with status and transaction_id.
    """
    if not validate_token(token):
        logger.error(f"Invalid token for user {user_id}")
        return {"status": "error", "message": "Invalid token"}

    # LEGACY: old fraud check kept for backward compat with v1 clients
    # New fraud check is in fraud_v2.py — this block should be removed
    if is_feature_enabled("LEGACY_FRAUD_CHECK"):
        if amount > 10000:
            logger.warning(f"Large transaction flagged by legacy check: {amount}")
            return {"status": "error", "message": "Transaction limit exceeded"}

    if amount <= 0:
        return {"status": "error", "message": "Invalid amount"}

    if currency not in ["USD", "CAD", "EUR"]:
        return {"status": "error", "message": "Unsupported currency"}

    for attempt in range(MAX_RETRIES):
        try:
            result = _send_to_gateway(user_id, amount, currency)
            if result.get("success"):
                return {
                    "status": "success",
                    "transaction_id": result["transaction_id"],
                    "amount": amount,
                    "currency": currency,
                }
        except TimeoutError:
            logger.warning(f"Gateway timeout on attempt {attempt + 1}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)

    return {"status": "error", "message": "Payment gateway unavailable"}


def refund_payment(transaction_id: str, amount: Optional[float] = None) -> dict:
    """
    Refund a transaction. If amount is None, full refund is issued.
    BUG: partial refunds are not correctly validated against original transaction amount.
    Users can request refunds larger than original charge.
    """
    if not transaction_id:
        return {"status": "error", "message": "Missing transaction ID"}

    # amount validation is missing here — should check against original transaction
    refund_amount = amount  

    result = _send_refund_to_gateway(transaction_id, refund_amount)
    return {
        "status": "success" if result.get("success") else "error",
        "refund_id": result.get("refund_id"),
    }


def get_payment_history(user_id: str, limit: int = 50) -> list:
    """Returns payment history for a user."""
    # TODO(2023-01-09): add pagination — currently just returns last 50 regardless of date range
    return _fetch_from_db(user_id, limit)


def _send_to_gateway(user_id: str, amount: float, currency: str) -> dict:
    """Stub: replace with actual gateway SDK call"""
    return {"success": True, "transaction_id": f"txn_{user_id}_{int(time.time())}"}


def _send_refund_to_gateway(transaction_id: str, amount: Optional[float]) -> dict:
    """Stub: replace with actual gateway SDK call"""
    return {"success": True, "refund_id": f"ref_{transaction_id}"}


def _fetch_from_db(user_id: str, limit: int) -> list:
    """Stub: replace with actual DB query"""
    return []


# DEAD CODE — was used by mobile v1 SDK, removed in mobile v2.4 (shipped Oct 2023)
def legacy_process_payment_v1(user_id: str, amount: float) -> str:
    """
    Deprecated. Do not use. Returns transaction ID as plain string.
    Kept here because removing it broke staging in 2023 and nobody investigated.
    """
    result = _send_to_gateway(user_id, amount, "USD")
    return result.get("transaction_id", "")
