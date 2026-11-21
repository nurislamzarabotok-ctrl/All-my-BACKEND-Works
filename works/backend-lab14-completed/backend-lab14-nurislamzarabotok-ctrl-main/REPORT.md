# Report, lab 14

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-08

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `hash_password` and `verify_password`
- [x] M2: registration stores a hash, the answer has no password
- [x] M3: my test of the salt
- [x] Bruno: 38 of 38 green
- [x] `pytest`: 51 passed, 0 failed

## What the database keeps

After the Bruno run, copy Aida's row from `SELECT id, name, password_hash FROM users`:

```
1|Aida|$argon2id$v=19$m=65536,t=3,p=4$7cHT2rqRbvpJjPbghb+ArQ$ypwHVxnuZzeCq/OCa1e1QUvB0NeZ2JuPk3oQANL2skk
```

Mark in your copy: the algorithm, the cost settings, the salt, the hash.

- Algorithm: `argon2id` (version `v=19`)
- Cost settings: `m=65536,t=3,p=4` (64 MiB memory, 3 iterations, 4 parallel lanes)
- Salt: `7cHT2rqRbvpJjPbghb+ArQ`
- Hash: `ypwHVxnuZzeCq/OCa1e1QUvB0NeZ2JuPk3oQANL2skk`

## Two users, one password

Aida and Timur have the same password. Why are their hashes different, and how does `verify_password` still know that the password is right?

Every time `hash_password` runs, Argon2 generates a fresh random salt and mixes it with the password before hashing, so two identical passwords produce completely different hash strings. Because the salt and cost parameters are saved inside the `$argon2id$...` string itself, `verify_password` reads the salt from the stored hash, hashes the candidate password with that exact salt, and checks if the result matches.

## SHA-256 and Argon2

Why is `hashlib.sha256(password.encode()).hexdigest()` not good enough for passwords? Give two reasons.

1. SHA-256 is designed to be extremely fast and takes almost no RAM, so an attacker with a GPU can test billions of candidate passwords per second by brute force, whereas Argon2 is deliberately slow and memory-hard (`m=65536`).
2. Plain `sha256(password)` has no random salt, so two users with the same password get the exact same digest and attackers can look up precomputed rainbow tables.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

When I first ran Bruno after adding `password_hash` to `User`, I got `OperationalError: table users has no column named password_hash`. It turned out `chat.db` was left over from before M2 and `Base.metadata.create_all(engine)` does not alter existing tables. Deleting `chat.db` and restarting the server fixed it.

## Sources

Course slides `backend-35-registration-hashing` and `pwdlib` documentation.
