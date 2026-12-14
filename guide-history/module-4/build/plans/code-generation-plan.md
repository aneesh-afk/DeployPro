# Module 4 Code Generation Plan

## Step 1: Parse the expense date
- [x] Import `datetime` at the top if not already present (it's already imported)
- [x] Parse `claim["expense_date"]` to a `date` object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] This converts the string "YYYY-MM-DD" to a date object for proper arithmetic

**Why:** Date arithmetic requires date objects, not strings. The `.fromisoformat()` method handles "YYYY-MM-DD" format directly.

## Step 2: Build the duplicate detection set
- [x] Create a helper function inside `decide_claim()`: `def normalize_vendor(v: str) -> str: return " ".join(v.upper().split())`
- [x] Build a set of (normalized_vendor, date) tuples: `seen = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This gives O(1) lookup time for duplicate checking

**Why:** Normalizing vendors (uppercase, collapse spaces) handles "Cafe  Aroma " vs "CAFE AROMA". Building the set once is efficient.

## Step 3: Check FIN-001 (meal limit)
- [x] Get the meal limit for the grade: `meal_limit = rules["meal_limit"].get(claim["grade"])`
- [x] If `meal_limit is None`, the check fails (unknown grade)
- [x] Otherwise, compare: `passed = claim["amount"] <= meal_limit`
- [x] Build the check dict with rule_id="FIN-001", name=f"Meal limit for grade {claim['grade']}", checked=f"₹{claim['amount']:,.0f} against limit ₹{meal_limit:,.0f}", passed=passed
- [x] Append to checks list

**Why:** Using `.get()` returns None if the grade isn't in the dict, which we handle as "unknown limit → manager review".

## Step 4: Check FIN-003 (deadline)
- [x] Calculate the age in days: `age_days = (today - expense_date).days`
- [x] Get max age: `max_age = rules["max_age_days"]`
- [x] Check if it passes: `passed = age_days <= max_age`
- [x] Build the check dict with rule_id="FIN-003", name="Expense age within deadline", checked=f"{age_days} days old (limit: {max_age} days)", passed=passed
- [x] Append to checks list

**Why:** `(today - expense_date).days` gives the number of calendar days. 30 days passes, 31 fails.

## Step 5: Check FIN-008 (duplicate)
- [x] Normalize the current vendor: `current_vendor = normalize_vendor(claim["vendor"])`
- [x] Check if the pair is in the set: `is_duplicate = (current_vendor, claim["expense_date"]) in seen`
- [x] Build the check dict with rule_id="FIN-008", name="Not a duplicate claim", checked=f"vendor '{claim['vendor']}' on {claim['expense_date']}", passed=not is_duplicate
- [x] Append to checks list

**Why:** The set lookup is O(1) and uses the normalized vendor. The check "passes" if it's NOT a duplicate.

## Step 6: Decide based on priority
- [x] Initialize: `decision, decided_by = "approved", "AUTO-001"`
- [x] Check FIN-008 first: if duplicate (checks[2]["passed"] is False), set `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else check FIN-003: if late (checks[1]["passed"] is False), set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else check FIN-001: if over limit or unknown grade (checks[0]["passed"] is False), set `decision = "manager_review"`, `decided_by = ""`
- [x] Otherwise keep `decision = "approved"`, `decided_by = "AUTO-001"`

**Why:** Priority matters: duplicates override deadline failures. Over-limit goes to review, not refusal, because it might be justified.

## Step 7: Return the result
- [x] Return: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] The return value matches the docstring spec exactly

## Step 8: Test with the locked tests
- [x] Run `uv run pytest tests/test_module4.py -v`
- [x] All 12 tests should pass
- [x] If any fail, read the error, understand what's wrong, fix it

## Step 9: Run all tests
- [x] Run `uv run pytest` to ensure earlier modules still work
- [x] If any fail, check if the issue is in claim_rules.py or elsewhere

## Step 10: Manual receipt test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Review the parsed receipt, then run `uv run ask.py "Yes, file it" --as E012`
- [x] Verify the response shows "Approved automatically (AUTO-001)"

## Step 11: Code quality check
- [x] Run `uv run check.py`
- [x] All checks should pass

## Notes for implementation

**Formatting amounts for display:**
Use `f"₹{amount:,.0f}"` for whole rupees (e.g., ₹2,500) or `f"₹{amount:,.2f}"` if decimals matter. The comma adds thousand separators for readability.

**Edge case handling:**
- Empty grade string "": `.get()` returns None, check fails, goes to manager_review ✓
- Exactly at limit: `<=` comparison passes ✓
- Day 30 vs day 31: Subtraction handles this correctly ✓

**Why we check all three rules:**
Even if the first check fails, we continue checking the others so the checks list is complete. This gives full transparency to the employee and manager about what was verified.
