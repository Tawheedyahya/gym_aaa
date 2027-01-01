# Authentication

JWT login with two tokens:
- **Access token:** sent as `Authorization: Bearer <token>` on API calls.
- **Refresh token:** used to get a new pair. Its ID (`jti`) is stored in the cache.

## Web vs mobile
Mobile = `X-Client: mobile` header **and** no `Origin` header.

| | Web | Mobile |
|---|---|---|
| Refresh token returned in | cookie | response body |
| Sent on refresh | cookie `refresh_token` | header `refresh_token` |
| Sent on logout | cookie `refresh_token` | header `X-Refresh-Token` |

## POST /login
1. Find the user by email.
2. Verify the password in a separate thread, so the server isn't blocked.
3. Suspended user → 403.
4. Create both tokens and store the refresh token.

## GET /me
Returns the logged-in user.

## POST /refresh
1. Check the token's signature, expiry and type.
2. Check it is still in the cache.
3. Check the user exists and isn't suspended.
4. Delete the old token and issue a new pair (rotation).

## POST /logout
1. Check the refresh token belongs to the logged-in user.
2. Remove it from the cache.
3. Mark the access token as revoked until it expires.
4. Web: delete the cookie.

## Errors
- **401:** wrong password, or bad, used or missing token
- **403:** account suspended