# Module 5: Requirement Verification Questions

## Question 1: HMAC signature format
The test expects a 64-character hex string. Should we:

A. Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`  
B. Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).digest()` and encode to base64  
C. Use a different hash algorithm like SHA-512  
D. Other (please describe)

**Recommended:** A - Use `.hexdigest()` for 64 hex characters

**Why:** The test `test_the_signature_is_hmac_sha256_in_hex` expects exactly 64 hex characters and checks that all characters are in "0123456789abcdef". The `.hexdigest()` method returns lowercase hex.

[Answer]: Use hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()

---

## Question 2: Token validation structure
When checking a token, what order should we validate in:

A. Split by dots → validate structure → check expiry → verify signature  
B. Split by dots → verify signature → validate structure → check expiry  
C. Split by dots → validate structure → verify signature → check expiry  
D. Other (please describe)

**Recommended:** C - Structure first, signature second, expiry last

**Why:** Validating the structure (number of parts, format of each part) before computing HMAC avoids doing cryptographic work on garbage input. Checking expiry last means we can distinguish "invalid signature" from "expired but valid signature."

[Answer]:C. Split by dots → validate structure → verify signature → check expiry  

---

## Question 3: Token structure validation
What should we check for a well-formed token:

A. Exactly 4 parts separated by dots, claim ID matches EXP-\d+, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars  
B. At least 3 parts, any claim ID format, any decision string  
C. Only check that it has 4 dots  
D. Other (please describe)

**Recommended:** A - Strict validation on all parts

**Why:** The docstring says "claim IDs look like EXP-0035, the decision is approve or reject, the expiry is digits, the signature is 64 hex characters." The test `test_a_badly_formed_token_is_refused` checks various malformed inputs.

[Answer]:A. Exactly 4 parts separated by dots, claim ID matches EXP-\d+, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars  

---

## Question 4: Timing-safe signature comparison
Why use `hmac.compare_digest()` instead of `==`:

A. To prevent timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte  
B. Because `==` doesn't work with bytes  
C. For better performance  
D. Other (please describe)

**Recommended:** A - Prevent timing attacks

**Why:** The rule states "compare signatures with hmac.compare_digest, never ==, so the time taken doesn't reveal how much of a forged signature was right." This is a standard security practice for cryptographic comparisons.

[Answer]:A. To prevent timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte  

---

## Question 5: First click wins implementation
How should we implement "first click wins":

A. `UPDATE claims SET status=?, decided_by='manager' WHERE claim_id=? AND status='manager_review'` then check rowcount  
B. `SELECT status FROM claims WHERE claim_id=?`, then if manager_review, do `UPDATE`  
C. Use a database lock to prevent concurrent access  
D. Other (please describe)

**Recommended:** A - Single guarded UPDATE with rowcount check

**Why:** The rule says "one guarded UPDATE whose WHERE clause includes status = 'manager_review'; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read."

[Answer]:A. `UPDATE claims SET status=?, decided_by='manager' WHERE claim_id=? AND status='manager_review'` then check rowcount  

---

## Question 6: Expiry boundary condition
If `now == expires_at`, is the token:

A. Expired (now >= expires_at means expired)  
B. Still valid (only now > expires_at means expired)  
C. Depends on timezone  
D. Other (please describe)

**Recommended:** A - Expired at exactly the expiry time

**Why:** The test `test_an_expired_link_is_refused` shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning when now equals expires_at, it's expired.

[Answer]:A. Expired (now >= expires_at means expired)  

---

## Assumptions

1. **The key is always 32 bytes:** The test uses `KEY = b"k" * 32`, and `approvals.py` creates 32 random bytes. HMAC-SHA256 works with any key length, but we'll assume 32 bytes.

2. **The payload for signing is always "claim_id.decision.expires_at":** The three parts joined by dots, with no trailing dot.

3. **Claim IDs follow the pattern EXP-\d+:** Based on the tests showing EXP-0035, EXP-0036, etc.

4. **Decision is exactly "approve" or "reject":** Lowercase, no other values.

5. **Expiry is an integer timestamp (seconds since epoch):** Based on the test using `NOW = 1_800_000_000`.

6. **The signature is always lowercase hex:** `.hexdigest()` returns lowercase by default, and the test checks for characters in "0123456789abcdef".

7. **Empty or whitespace-only tokens are invalid:** The test shows "" and "nonsense" should return ("invalid", "", "").

8. **record_decision() receives a Connection, not a cursor:** The function should execute directly on the connection object.

9. **new_status can be "approved" or "rejected":** Based on `approvals.py` showing `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

10. **The decided_by value is always "manager":** As shown in the test `test_the_first_click_records_the_decision`.
