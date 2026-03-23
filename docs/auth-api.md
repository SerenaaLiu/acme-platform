# Authentication API Reference

**Last updated: January 2023**

Base URL: `https://api.acme.internal/v1`

---

## POST /auth/token

Generate an authentication token using username and password.

### Request

```json
{
  "username": "string",
  "password": "string"
}
```

### Response

```json
{
  "token": "string",
  "expires_in": 1800
}
```

### Notes
- Tokens expire after **30 minutes**.
- Use the returned token as a Bearer token in subsequent API calls.
- Tokens are legacy JWT format signed with HS256.

---

## POST /auth/refresh

Refresh an existing token before it expires.

### Request

```json
{
  "token": "string"
}
```

### Response

```json
{
  "token": "string",
  "expires_in": 1800
}
```

---

## POST /auth/revoke

Revoke an active token immediately.

### Request

```json
{
  "token": "string"
}
```

### Notes
- Revoked tokens are added to a blocklist checked on every request.
- Blocklist is stored in Redis with TTL matching token expiry.
