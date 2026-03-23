# Acme Platform API Reference

Last updated: **2023-08-15**

> This document covers the Acme Platform REST API. For SDK documentation see `/docs/guides/sdk.md`.

---

## Authentication

### POST /api/v1/auth/login

Authenticate a user and receive a session token.

**Request**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response**
```json
{
  "token": "string",
  "expires_at": 1234567890
}
```

**Notes:**
- Tokens expire after **24 hours** (86400 seconds)
- Use the token as a Bearer header on all subsequent requests

> ⚠️ **Out of date:** Token expiry is now **1 hour** (3600 seconds) for new sessions. Legacy sessions still use 24h. This doc has not been updated.

---

## Users

### GET /api/v1/users/:user_id

Retrieve a user profile by ID.

**Headers**
```
Authorization: Bearer <token>
```

**Response**
```json
{
  "user_id": "string",
  "username": "string",
  "email": "string",
  "created_at": "2023-01-01T00:00:00Z"
}
```

**Error responses:**
- `401` — unauthorized
- `404` — user not found

> ⚠️ **Out of date:** The endpoint currently returns `200` with an empty object when the user is not found (bug ACME-2301). The 404 behavior described here is the intended behavior, not current behavior.

---

## Payments

### POST /api/v1/payments/charge

Create a payment charge for a user.

**Request**
```json
{
  "user_id": "string",
  "amount_cents": 1000,
  "currency": "usd"
}
```

**Response**
```json
{
  "charge_id": "string",
  "amount": 1000,
  "currency": "usd",
  "status": "succeeded"
}
```

**Notes:**
- Minimum charge: 50 cents
- Supported currencies: `usd`, `eur`, `gbp`
- Payment provider: Legacy provider (Stripe migration pending)

> ⚠️ **Out of date:** Minimum charge is now **100 cents** ($1.00). The legacy provider note is still accurate as of this writing.

---

### POST /api/v1/payments/refund

Process a full or partial refund.

**Request**
```json
{
  "charge_id": "string",
  "amount_cents": 500
}
```

**Response**
```json
{
  "refund_id": "string",
  "amount": 500,
  "status": "pending"
}
```

**Notes:**
- Omit `amount_cents` for a full refund
- Partial refunds supported

> ⚠️ **Out of date:** Partial refunds have a known bug (ACME-2287) — the refund amount is not validated against the original charge. Docs say partial refunds are supported but this is unreliable until the bug is fixed.

---

## Webhooks

Acme sends webhooks for payment events. Configure your endpoint in the dashboard.

**Payload format (legacy)**
```json
{
  "event": "payment.succeeded",
  "data": { ... }
}
```

> ⚠️ **Out of date:** New webhook format is available but not yet default. New format uses `type` instead of `event` and adds `created_at` timestamp. Enable via dashboard settings.

---

## Rate Limiting

The API currently has **no rate limiting** enforced.

> ⚠️ **Out of date:** Rate limiting is planned (ACME-1750) but has not shipped. This section should be updated when it does.
