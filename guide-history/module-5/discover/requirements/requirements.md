# Module 5 Requirements: Signed Approval Links

## Goal

Implement four functions that create and verify tamper-proof approval links using HMAC-SHA256 signatures, and record manager decisions with "first click wins" logic. The manager stays in control because links can't be forged (only the desk knows the secret key) and decisions can't be changed once made (atomic database update).

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload (UTF-8 encoded) using the given key, returning exactly 64 lowercase hexadecimal characters.

**Why this matters:** HMAC (Hash-based Message Authentication Code) proves that the desk created this link. Without the secret key, an attacker can't forge a valid signature for a modified token. SHA-256 is the standard cryptographic hash for this purpose.

**How it's tested:** `test_the_signature_is_hmac_sha256_in_hex` verifies the exact signature for a known input, checks that different inputs produce different signatures, and confirms all characters are hex (0-9, a-f).

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` assembles the four-part token: `claim_id.decision.expires_at.signature`, where the signature is the HMAC of the first three parts joined by dots.

**Why this matters:** The token format is the contract between the desk and the manager's browser. The URL carries all the information needed to verify and act on the decision, with no server-side session required.

**How it's tested:** `test_a_good_link_works` creates a token and verifies it has the right structure (starts with the claim ID, has exactly 3 dots).

### FR3: Token validation with timing-safe comparison
`check_token(token, key, now)` validates the token structure, recomputes the signature, compares it using `hmac.compare_digest()`, checks the expiry, and returns `(outcome, claim_id, decision)`.

**Validation steps in order:**
1. Split the token by dots and check structure: 4 parts, claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
2. Recompute the signature for the first three parts and compare with `hmac.compare_digest()`
3. Check if `now >= expires_at` (expired at exactly the expiry time)

**Outcomes:**
- "invalid": wrong structure or signature mismatch → return `("invalid", "", "")`
- "expired": valid signature but past the expiry → return `("expired", claim_id, decision)`
- "ok": valid and not expired → return `("ok", claim_id, decision)`

**Why timing-safe comparison matters:** Regular string comparison (`==`) exits as soon as it finds a mismatch, so the time taken reveals how many characters were correct. An attacker could measure response times to guess the signature byte-by-byte. `hmac.compare_digest()` always takes the same time regardless of where the mismatch is.

**How it's tested:**
- `test_a_changed_letter_is_refused` tries changing each part of the token (signature, decision, claim ID, expiry)
- `test_a_link_signed_with_another_key_is_refused` verifies wrong-key signatures fail
- `test_a_badly_formed_token_is_refused` checks various malformed inputs
- `test_an_expired_link_is_refused` confirms expired links are detected

### FR4: First click wins (atomic decision recording)
`record_decision(conn, claim_id, new_status)` updates the claim status only if it's still `'manager_review'`, using a single guarded UPDATE. Returns `True` if this click was first (rowcount = 1), `False` if someone already decided (rowcount = 0).

**The SQL:**
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

**Why one UPDATE, not SELECT then UPDATE:** If two clicks arrive at the same moment, two separate SELECTs could both see `status = 'manager_review'` and both proceed to UPDATE. The guarded UPDATE is atomic: the database guarantees only one UPDATE will find `status = 'manager_review'`, so only one click wins.

**Why no commit:** `approvals.py` manages the transaction. It calls `record_decision()` inside a `BEGIN IMMEDIATE...COMMIT` block, so the decision and the approval_requests table update happen together or not at all.

**How it's tested:**
- `test_the_first_click_records_the_decision` verifies the first click sets status to "approved" and decided_by to "manager"
- `test_a_second_click_changes_nothing` verifies a second click (even with a different decision) doesn't change anything
- `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims already decided or refused are never changed

## Guardrails (enforced in code)

### G1: Links can't be forged or tampered
Every token carries an HMAC-SHA256 signature computed with a secret key (32 random bytes in `data/approval.key`) that only the desk knows. Changing even one character in the claim ID, decision, or expiry invalidates the signature.

**Why this is critical:** A manager can't be tricked by a forged link (e.g., someone emailing "click here to approve my claim"). The desk controls which claims get approval links, and only links the desk creates will work.

### G2: Timing attacks are prevented
Signature comparison uses `hmac.compare_digest()`, which takes constant time regardless of how many characters match. Regular comparison would leak information through timing.

**Why this is critical:** Without timing-safe comparison, an attacker could measure response times to guess the signature. With a 64-character hex signature, this would take many requests but is theoretically possible.

### G3: First click wins, enforced atomically
The database UPDATE's WHERE clause includes `status = 'manager_review'`, and the rowcount tells us whether the update happened. Two simultaneous clicks can't both succeed.

**Why this is critical:** If the manager accidentally double-clicks, or if Approve and Reject links are clicked at nearly the same moment (by mistake or malicious intent), only the first decision counts. The manager stays in control: one decision per claim.

### G4: Decisions are immutable
Once a claim moves out of `'manager_review'` status, `record_decision()` returns False and changes nothing. A claim can't be un-approved or un-rejected by clicking another link.

**Why this is critical:** Financial decisions must be final. Once approved, the claim gets paid. Allowing changes would create audit and compliance problems.

## What will not be built

- Link generation (handled by `approvals.py`)
- Link expiry management (handled by `approvals.py`)
- Email notifications to managers (future feature)
- Audit log of who clicked when (the approval_requests table has decided_at, but detailed logging is not in this module)

## Testing Strategy

- **Unit tests:** `tests/test_module5.py` has 11 tests covering signature generation, token creation, validation (good, bad, expired, forged), and first-click-wins logic. All are pure Python with no web server or API key needed.
- **Integration tests:** Terminal commands `approvals.py list` and `approvals.py decide` test the full flow with the real database.
- **Full suite:** `uv run pytest` ensures the new code doesn't break earlier modules.
- **Code quality:** `uv run check.py` checks linting and configuration.
