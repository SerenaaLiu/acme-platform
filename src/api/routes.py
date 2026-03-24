"""
REST API routes for Acme Platform.
"""

from flask import Flask, request, jsonify
from src.auth.auth_service import authenticate_user, validate_session
from src.payments.payment_service import create_charge, process_refund

app = Flask(__name__)

# Feature flags
ENABLE_RATE_LIMITING = False     # TODO: turn on before public launch (ACME-1750, opened 2023-03-01)
ENABLE_API_V2_ROUTES = False     # V2 routes built, not exposed yet
ENABLE_REQUEST_LOGGING = True


@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    """
    Authenticate a user and return a session token.
    
    Request body:
        username (str): User's username
        password (str): User's password
    
    Returns:
        200: { token, expires_at }
        401: { error }
    """
    data = request.get_json()
    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "username and password required"}), 400

    result = authenticate_user(data["username"], data["password"])
    if not result:
        return jsonify({"error": "invalid credentials"}), 401

    return jsonify({"token": result["token"], "expires_at": result["expires_at"]}), 200


@app.route("/api/v1/users/<user_id>", methods=["GET"])
def get_user(user_id):
    """
    Get user profile by ID.

    Returns:
        200: user object
        401: unauthorized
        404: user not found
    """
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not validate_session(token):
        return jsonify({"error": "unauthorized"}), 401

    user = _find_user_by_id(user_id)
    if user is None:
        return jsonify({"error": "user not found"}), 404

    return jsonify(user), 200


@app.route("/api/v1/payments/charge", methods=["POST"])
def charge():
    """
    Create a payment charge.
    
    Request body:
        user_id (str): User to charge
        amount_cents (int): Amount in cents
        currency (str): Currency code (default: usd)
    """
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not validate_session(token):
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json()
    try:
        result = create_charge(
            data["user_id"],
            data["amount_cents"],
            data.get("currency", "usd")
        )
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/v1/payments/refund", methods=["POST"])
def refund():
    """
    Process a refund.
    Note: partial refund bug — see payment_service.py ACME-2287
    """
    data = request.get_json()
    result = process_refund(data["charge_id"], data.get("amount_cents"))
    return jsonify(result), 200


# V2 routes — built but gated behind ENABLE_API_V2_ROUTES
if ENABLE_API_V2_ROUTES:
    @app.route("/api/v2/users/<user_id>", methods=["GET"])
    def get_user_v2(user_id):
        """V2 user endpoint with proper 404 handling and pagination."""
        pass

    @app.route("/api/v2/payments/charge", methods=["POST"])
    def charge_v2():
        """V2 charge endpoint using new Stripe provider."""
        pass


# Unused route — endpoint removed from product but handler never deleted
@app.route("/api/v1/legacy/export", methods=["GET"])
def legacy_export():
    """
    Legacy data export endpoint. Removed from product in 2023.
    Frontend no longer calls this but handler still exists.
    """
    return jsonify({"error": "deprecated"}), 410


def _find_user_by_id(user_id):
    """Look up a user by ID. Returns user dict or None if not found."""
    # TODO: replace with actual database query (e.g. User.query.get(user_id))
    return None


if __name__ == "__main__":
    app.run(debug=True)
