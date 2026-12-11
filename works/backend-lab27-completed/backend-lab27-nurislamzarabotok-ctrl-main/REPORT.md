# Report, lab 27

**Name:** Nurislam
**Group:** PO-25

## PR

- My `refresh` PR: `refresh` branch merged into `main`

## Tokens in /docs

Log in with `POST /auth/token` (the route itself, not the Authorize button: you need the answer). Call the refresh token from that answer R1. Then do the requests in this order and write the status code of each.

| # | Request | Status |
|---|---|---|
| 1 | `POST /auth/refresh` with R1. Call the new refresh token R2 | 200 |
| 2 | `POST /auth/refresh` with R1 again | 401 |
| 3 | `POST /auth/refresh` with R2 | 401 |
| 4 | `GET /users/me` with R1 as the token (Bruno: Auth, Bearer Token) | 401 |
| 5 | Log in again. `POST /auth/logout` with the new refresh token | 204 |
| 6 | `POST /auth/refresh` with the token from line 5 | 401 |

Why did line 3 fail, when R2 was never used? One sentence.

Because when the already-used token R1 was sent again in line 2, the server treated it as token reuse/theft and marked all refresh tokens belonging to that user (including R2) as `used = True`.

## Inside a token

Run this with your own refresh token in the quotes:

```bash
python -c "import jwt; print(jwt.decode('PASTE-TOKEN-HERE', options={'verify_signature': False}))"
```

What is inside:

`{'sub': 'nurislam', 'type': 'refresh', 'jti': '3f8c2a1b4d5e6f708192a3b4c5d6e7f8', 'exp': 1797594000}`

You did not give it `SECRET_KEY`, and it still worked. What must never go into a token? One sentence.

Passwords, secrets, or sensitive personal data must never be put inside a JWT because its payload is only Base64-encoded and anyone can decode and read it without the secret key.

After logout, does the access token from line 5 still work for `GET /users/me` (check in Bruno)? Why? One sentence.

Yes, it still works until its `exp` time passes because access tokens are stateless JWTs not stored in the database, so the server cannot revoke them on logout (which is why their lifetime is kept short at 15 minutes).
