# GitHub Issues — paste these into acme-platform repo
# Create each as a separate issue with the labels indicated

---

## ISSUE 1
Title: GET /api/v1/users/:user_id returns 200 with empty object instead of 404
Labels: bug
Body:
When a user ID that doesn't exist in the database is requested, the endpoint returns:
```json
HTTP 200
{}
```
Expected behavior: `HTTP 404 { "error": "user not found" }`

This is causing silent failures in the frontend — the user profile page renders blank instead of showing an error state.

Relevant file: `src/api/routes.py` — `get_user()` function
Ticket reference: ACME-2301

---

## ISSUE 2
Title: Partial refunds allow refunding more than the original charge amount
Labels: bug
Body:
The `process_refund()` function does not validate that `amount_cents` is less than or equal to the original charge amount.

Steps to reproduce:
1. Create a charge for $10.00 (1000 cents)
2. Call refund with amount_cents=5000
3. Refund succeeds for $50.00

This is a financial risk. The validation check is missing in `src/payments/payment_service.py`.

Ticket reference: ACME-2287

---

## ISSUE 3
Title: Legacy MD5 password hashing still in use for ~200 users
Labels: bug, tech-debt
Body:
The `authenticate_user_legacy()` function in `src/auth/auth_service.py` uses MD5 hashing for password comparison. This is cryptographically insecure.

Approximately 200 users remain on the legacy auth path (gated by `ENABLE_LEGACY_AUTH = True`).

These users need to be migrated to bcrypt and the legacy path removed.

Ticket reference: ACME-1849

---

## ISSUE 4
Title: Remove ENABLE_LEGACY_AUTH feature flag and legacy auth path
Labels: tech-debt, feature-flag
Body:
`ENABLE_LEGACY_AUTH` has been `True` since November 2022. The OAuth migration is complete. This flag and the `authenticate_user_legacy()` function should be removed.

Blocked by: ACME-1849 (migrate remaining legacy users first)

Files affected:
- `src/auth/auth_service.py` — remove flag, legacy function, and LEGACY_SESSION_TIMEOUT constant
- `src/api/routes.py` — verify no direct references

---

## ISSUE 5  
Title: Remove ENABLE_NEW_PAYMENT_PROVIDER flag — Stripe migration stalled
Labels: tech-debt, feature-flag
Body:
`ENABLE_NEW_PAYMENT_PROVIDER` has been `False` since Q3 2023 when the Stripe migration was paused. The implementation in `_charge_via_stripe()` is complete and ready.

Decision needed: either flip the flag and complete the migration, or remove the dead Stripe code entirely.

Files: `src/payments/payment_service.py`
Ticket reference: ACME-2041

---

## ISSUE 6
Title: API reference docs are out of date in 4 places
Labels: tech-debt, docs
Body:
`docs/api/reference.md` was last updated August 2023 and has known inaccuracies:

1. Token expiry documented as 24h — actual is 1h for new sessions
2. GET /users/:id — docs say 404 on missing user, actual returns 200 with empty object
3. Minimum charge documented as 50 cents — actual is 100 cents
4. Webhook format — new format available but docs only describe legacy format

New hires and partner teams are filing support requests because they're trusting these docs.
