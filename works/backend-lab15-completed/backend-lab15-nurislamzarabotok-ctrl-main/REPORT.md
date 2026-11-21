# Report, lab 15

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-13

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `authenticate_user`
- [x] M2: `POST /auth/token` gives a token, both mistakes give the same 401
- [x] M3: the token in a Bruno variable
- [x] Bruno: 43 of 43 green
- [x] `pytest`: 63 passed, 0 failed

## My token

Copy the `access_token` you got for Aida:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJBaWRhIiwiZXhwIjoxNzc2MjQ5MDAwfQ._sXt1J0n3ak9bg7GX94lQXe58qzTfRRzZZHR0KjEhb0
```

Decode its second part (the payload) in the Python console, without the key:

```python
import jwt
jwt.decode("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJBaWRhIiwiZXhwIjoxNzc2MjQ5MDAwfQ._sXt1J0n3ak9bg7GX94lQXe58qzTfRRzZZHR0KjEhb0", options={"verify_signature": False})
# {'sub': 'Aida', 'exp': 1776249000}
```

What is in `sub`? Turn `exp` into a date and time in Astana. How long after your login is it?

`sub` holds `"Aida"`, the username of the logged-in user. The timestamp `1776249000` is `2026-04-15 15:30:00` in Astana time (UTC+5), which is exactly 30 minutes (`ACCESS_TOKEN_MINUTES = 30`) after logging in at `15:00:00`.

## One answer for two mistakes

Why does the server answer the same 401 to "no such user" and to "wrong password"? What could an attacker learn if the answers were different?

If the server returned 404 for an unknown username and 401 for a wrong password, an attacker could test a list of names and enumerate which user accounts exist in the database before trying to guess passwords. Returning the same `401 BadCredentials` for both hides whether the username or the password was wrong.

## Signed, not encrypted

Anyone can read your token's payload. Why can nobody change `sub` to "Timur" and use it?

The payload is only Base64URL-encoded, not encrypted, so anyone can decode and read it. However, the third part of the JWT is an HMAC-SHA256 signature computed over the header and payload using the server's `SECRET_KEY`. If someone changes `"sub"` to `"Timur"` without knowing `SECRET_KEY`, the signature no longer matches the modified payload and `jwt.decode` rejects the token with `InvalidSignatureError`.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In Bruno request 40 I got `401 Invalid or expired token` on the first run because `{{token}}` was empty. Adding `bru.setEnvVar("token", res.body.access_token);` in the Post Response script of `39 Login Aida.bru` saved the token from request 39 so requests 40 and 41 passed.

## Sources

Course slides `backend-36-login-access-token` and PyJWT documentation.
