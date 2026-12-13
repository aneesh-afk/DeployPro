# Module 4 Execution Plan

## Files to change

### 1. `claim_rules.py` - Fill in `decide_claim()`

**What:** Implement the three-rule decision logic in the empty `decide_claim()` function.

**How:**
1. Parse `expense_date` from string to `date` object once at the start
2. Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
3. Check FIN-001: Look up the meal limit for the grade, compare amount, record check
4. Check FIN-003: Calculate age in days (`today - expense_date`), compare to max_age_days, record check
5. Check FIN-008: Check if (normalized_vendor, expense_date) is in the duplicate set, record check
6. Decide based on priority: duplicate → refused (FIN-008), late → refused (FIN-003), over limit or unknown grade → manager_review, all pass → approved (AUTO-001)
7. Return dict with decision, decided_by, and checks list

**Why this order:** This is the only file that changes. The function is pure Python with no dependencies beyond datetime, making it fast and testable.

## Tests to write

No new test files needed. The locked tests in `tests/test_module4.py` already cover all scenarios (12 tests). If edge cases emerge during implementation, I'll add them in `tests/test_module4_extra.py`.

## What will not be done

- **No AI-based decision logic:** The function operates only on structured data, never on unstructured text or AI outputs.
- **No database queries inside decide_claim():** The earlier_claims list is passed in, so the function doesn't need to fetch it.
- **No configuration files:** The rules dict is passed in, already loaded from the rule card CSV by the caller.
- **No logging or notifications:** The function returns a result; the caller handles logging and user feedback.

## Verification steps

After implementation:
1. Run `uv run pytest tests/test_module4.py` - all 12 tests must pass
2. Run `uv run pytest` - all tests including earlier modules must pass
3. Run the manual receipt test: upload RC-14.png, confirm, file, verify "Approved automatically (AUTO-001)"
4. Run `uv run check.py` - all checks must pass

## Key design decisions explained

### Vendor normalization
Using `" ".join(vendor.upper().split())` instead of `.replace(" ", "")` because:
- It handles multiple consecutive spaces ("Cafe  Aroma" → "CAFE AROMA")
- It strips leading and trailing whitespace automatically
- It's readable and predictable

### Date comparison
Using `(today - expense_date).days` instead of string comparison because:
- It handles month/year boundaries correctly (e.g., 2026-11-09 to 2026-12-09 is exactly 30 days)
- It's explicit about what we're measuring (calendar days)
- It follows the requirement to "compare dates as dates"

### Set-based duplicate detection
Building a set once at the start, then doing `if (vendor, date) in seen:` because:
- O(1) lookup time, so the function scales to thousands of claims
- Clear and simple logic
- Follows the requirement to "build a set... so each check is one lookup"

### Decision priority
Checking all three rules first, then deciding based on priority because:
- The checks list must show all three results for transparency
- Duplicates override deadline failures (shown in tests)
- Over-limit goes to review, not refusal (might be justified)
