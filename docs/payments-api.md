# Payments API Reference

**Last updated: March 2023**

Base URL: `https://api.acme.internal/v1`

---

## POST /payments/process

Process a payment for a user.

### Request

```json
{
  "user_id": "string",
  "amount": "number",
  "currency": "string",
  "token": "string"
}
```

**Supported currencies:** `USD`, `CAD`

### Response

```json
{
  "status": "success" | "error",
  "transaction_id": "string",
  "message": "string"
}
```

### Notes
- Transactions above **$10,000** are automatically blocked by the fraud detection system.
- Authentication uses **legacy JWT tokens** issued by the `/auth/token` endpoint.
- Retry logic is handled client-side — the API does not retry failed gateway calls.

---

## POST /payments/refund

Refund a previously processed transaction.

### Request

```json
{
  "transaction_id": "string",
  "amount": "number (optional — omit for full refund)"
}
```

### Response

```json
{
  "status": "success" | "error",
  "refund_id": "string"
}
```

### Notes
- Partial refunds must not exceed the original transaction amount *(enforced server-side)*.
- Refund processing takes **3-5 business days**.

---

## GET /payments/history

Returns payment history for a user.

### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | yes | The user ID |
| limit | integer | no | Max results (default: 20, max: 100) |

### Response

```json
{
  "payments": [...],
  "total": "number"
}
```

---

## Authentication

All endpoints require a `Authorization: Bearer <token>` header.

Tokens are issued via `POST /auth/token` using username/password credentials.

Token expiry: **30 minutes**
