# Module 5 Execution Plan

## Files to change

### 1. `links.py` - Fill in four functions

**What:** Implement `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

**How:**
1. **`sign(payload, key)`**: Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to get 64 hex characters
2. **`make_token(claim_id, decision, expires_at, key)`**: Join the first three parts with dots, sign that string, append the signature
3. **`check_token(token, key, now)`**: Split by dots, validate structure (4 parts, formats), recompute signature, compare with `hmac.compare_digest()`, check expiry
4. **`record_decision(conn, claim_id, new_status)`**: Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`, return `rowcount == 1`

**Why this order:** This is the only file that changes. The functions are pure Python (except `record_decision` which uses SQLite) with no FastAPI or external dependencies.

## Tests to write

No new test files needed. The locked tests in `tests/test_module5.py` already cover all scenarios (11 tests). If edge cases emerge during implementation, I'll add them in `tests/test_module5_extra.py`.

## What will not be done

- **No link generation in links.py:** `approvals.py` handles creating links with the secret key
- **No expiry calculation:** `approvals.py` decides when links expire (48 hours)
- **No web pages:** `approval_pages.py` already handles the HTML
- **No email notifications:** Future feature not in this module
- **No detailed audit logging:** We record the decision but not every click

## Verification steps

After implementation:
1. Run `uv run pytest tests/test_module5.py` - all 11 tests must pass
2. Run `uv run pytest` - all tests including earlier modules must pass
3. Run `uv run approvals.py list` - verify a waiting claim shows with Approve/Reject links
4. Run `uv run approvals.py decide "<approve link>"` - verify "Decision recorded: approved"
5. Run the same command again - verify "Decision already recorded"
6. Run `uv run check.py` - all checks must pass

## Key design decisions explained

### HMAC-SHA256 for signatures
Using HMAC instead of just SHA256 because:
- HMAC includes the secret key, so only someone with the key can create valid signatures
- SHA256 alone would let anyone create "signatures" - they're just hashes
- HMAC-SHA256 is the standard for message authentication in security protocols

### Timing-safe comparison with hmac.compare_digest()
Using `hmac.compare_digest()` instead of `==` because:
- String comparison exits early when it finds a mismatch
- An attacker could measure response times to guess the signature byte-by-byte
- `hmac.compare_digest()` always takes the same time, preventing timing attacks
- This is a standard security practice for cryptographic comparisons

### Validation order: structure → signature → expiry
Checking structure first because:
- Avoids doing HMAC computation on garbage input
- Fast rejection of obviously invalid tokens
- Then signature validation proves authenticity
- Finally expiry check (which only matters if the signature is valid)

### Guarded UPDATE for first-click-wins
Using `WHERE status = 'manager_review'` because:
- The database guarantees atomic execution
- Two simultaneous UPDATEs can't both find `status = 'manager_review'`
- Rowcount tells us immediately if we won the race
- No need for explicit locking or separate transactions

### No commit in record_decision()
`approvals.py` manages the transaction because:
- It updates both the claims table and approval_requests table
- Both must succeed together (atomic)
- If either fails, both roll back
- Letting the caller control the transaction boundary is cleaner
