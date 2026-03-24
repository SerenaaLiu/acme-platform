# Acme Platform API Reference

Last updated: **2026-03-24**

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
- Tokens expire after **1 hour** (3600 seconds) for new sessions
- Legacy sessions (issued before Q1 2023) may still use 24-hour expiry
- Use the token as a Bearer header on all subsequent requests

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

> **Known issue (ACME-2301):** This endpoint currently returns `200` with an empty object `{}` when the user is not found, instead of `404`. Handle both cases in client code until the bug is fixed.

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
- Minimum charge: **100 cents** ($1.00)
- Supported currencies: `usd`, `eur`, `gbp`
- Payment provider: Legacy provider (Stripe migration pending)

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

**Payload format (legacy — current default)**
```json
{
  "event": "payment.succeeded",
  "data": { ... }
}
```

**Payload format (new — opt-in via dashboard settings)**
```json
{
  "type": "payment.succeeded",
  "created_at": "2026-01-01T00:00:00Z",
  "data": { ... }
}
```

> **Note:** The legacy format is still the default. To use the new format, enable it in your dashboard settings. The new format uses `type` instead of `event` and includes a `created_at` timestamp.

---

## Rate Limiting

The API currently has **no rate limiting** enforced.

> ⚠️ **Out of date:** Rate limiting is planned (ACME-1750) but has not shipped. This section should be updated when it does.
