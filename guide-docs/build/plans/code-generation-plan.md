# Module 5 Code Generation Plan

## Step 1: Import required modules
- [x] Import `hmac` for HMAC signature generation
- [x] Import `hashlib` for SHA256 hash algorithm
- [x] Import `re` for regex pattern matching

**Why:** These are the standard library modules we need for cryptographic signatures and validation.

## Step 2: Implement `sign(payload, key)`
- [x] Create HMAC object: `h = hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hex digest: `return h.hexdigest()`
- [x] This produces exactly 64 lowercase hex characters

**Why:** `hmac.new()` creates the HMAC with the key and hash algorithm. `.hexdigest()` returns the hash as lowercase hex, which is what the tests expect.

## Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate the signature: `signature = sign(payload, key)`
- [x] Return the full token: `return f"{payload}.{signature}"`

**Why:** The token format is fixed: three parts joined by dots, then the signature. We reuse `sign()` to avoid duplicating the HMAC logic.

## Step 4: Implement `check_token(token, key, now)` - structure validation
- [x] Handle empty or malformed input: if not token or not isinstance(token, str), return `("invalid", "", "")`
- [x] Split by dots: `parts = token.split(".")`
- [x] Check we have exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim ID with regex: `if not re.match(r'^EXP-\d+$', claim_id): return ("invalid", "", "")`
- [x] Validate decision: `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expiry is digits: `if not expiry_str.isdigit(): return ("invalid", "", "")`
- [x] Validate signature is 64 hex chars: `if len(provided_sig) != 64 or not all(c in "0123456789abcdef" for c in provided_sig): return ("invalid", "", "")`

**Why:** We validate the structure before doing any cryptographic work. This rejects garbage input quickly and ensures we can safely parse the parts.

## Step 5: Implement `check_token()` - signature verification
- [x] Recompute the signature for the first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Generate expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using timing-safe function: `if not hmac.compare_digest(provided_sig, expected_sig): return ("invalid", "", "")`

**Why:** We must use `hmac.compare_digest()` instead of `==` to prevent timing attacks. This function always takes the same time regardless of where the mismatch is.

## Step 6: Implement `check_token()` - expiry check
- [x] Parse expiry as int: `expires_at = int(expiry_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] If we get here, everything is valid: `return ("ok", claim_id, decision)`

**Why:** We check expiry last because it only matters if the signature is valid. The test shows that `now >= expires_at` means expired (at exactly the expiry time, it's expired).

## Step 7: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the rowcount: `rowcount = cursor.rowcount`
- [x] Return whether this click was first: `return rowcount == 1`

**Why:** The WHERE clause includes `status = 'manager_review'`, so the UPDATE only succeeds if no one has decided yet. The rowcount tells us immediately if we won the race. We don't commit because the caller manages the transaction.

## Step 8: Test with the locked tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] All 11 tests should pass
- [x] If any fail, read the error, understand what's wrong, fix it

## Step 9: Run all tests
- [x] Run `uv run pytest` to ensure earlier modules still work
- [x] If any fail, check if the issue is in links.py or elsewhere

## Step 10: Manual approval test
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] If no claims are waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy one of the Approve links from the list
- [x] Run `uv run approvals.py decide "<approve link>"`
- [x] Verify it prints "Decision recorded: approved"
- [x] Run the same command again
- [x] Verify it prints "Decision already recorded"

## Step 11: Code quality check
- [x] Run `uv run check.py`
- [x] All checks should pass

## Notes for implementation

**Security considerations:**
- Never print, log, or commit the secret key
- Always use `hmac.compare_digest()` for signature comparison
- Validate structure before cryptographic operations (defense in depth)

**Edge cases to handle:**
- Empty string token: should return `("invalid", "", "")`
- Token with wrong number of parts: should return `("invalid", "", "")`
- Claim ID not matching EXP-\d+: invalid
- Decision not "approve" or "reject": invalid
- Expiry not all digits: invalid
- Signature not exactly 64 hex chars: invalid
- Exactly at expiry time: expired

**Why the validation order matters:**
1. Structure check is fast and catches obviously wrong input
2. Signature verification proves authenticity (expensive operation)
3. Expiry check only matters if signature is valid
