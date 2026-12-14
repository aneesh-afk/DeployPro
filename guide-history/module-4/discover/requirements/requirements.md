# Module 4 Requirements: Claim Decision in Code

## Goal

Implement `decide_claim()` as a pure Python function that applies three Finance policy rules (FIN-001, FIN-003, FIN-008) to decide whether an expense claim is approved, refused, or needs manager review. The function must be impossible to fool with AI prompt injection because it operates only on data, never on instructions.

## Functional Requirements

### FR1: FIN-001 Meal limit by grade
The function checks the claim amount against the meal limit for the employee's grade. Each grade has a different limit: Grade 1 is ₹1,500, Grade 2 is ₹2,000, Grade 3 is ₹2,500 (from the rules dict). A claim at or under the limit passes; one rupee over fails.

**Why this matters:** This prevents employees from claiming more than their grade allows. The limit is stored in the rules dict (read from the rule card CSV), so changing policy is a data change, not a code change.

**Test:** `test_exactly_at_the_meal_limit_passes` shows ₹2,500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` shows ₹2,501 goes to manager review.

### FR2: FIN-003 Deadline (30 days)
The function calculates the age of the expense by subtracting expense_date from today. If the age is at most max_age_days (30) calendar days, it passes. Day 30 passes, day 31 fails.

**Why this matters:** Claims must be filed promptly. Comparing dates as date objects (not strings) ensures correct arithmetic across month and year boundaries.

**Test:** `test_thirty_days_old_passes` shows an expense from 2026-11-09 passes on 2026-12-09 (exactly 30 days). `test_thirty_one_days_old_is_refused_by_fin_003` shows 2026-11-08 is refused on 2026-12-09 (31 days).

### FR3: FIN-008 Duplicate detection
The function builds a set of (normalized_vendor, expense_date) pairs from earlier_claims once, then checks if the current claim's pair is in that set. Vendors are normalized by converting to uppercase and collapsing multiple spaces: `" ".join(vendor.upper().split())`. This makes "Cafe  Aroma " match "CAFE AROMA".

**Why this matters:** Prevents double-payment for the same meal. The set-based lookup is O(1) however many claims there are, and normalizing vendors prevents trivial bypasses like adding extra spaces.

**Test:** `test_a_duplicate_is_refused_by_fin_008` shows "Cafe  Aroma " on 2026-12-07 matches "CAFE AROMA" on the same date. `test_same_vendor_on_another_day_is_not_a_duplicate` shows the same vendor on a different date is allowed.

### FR4: Decision priority
If a claim fails multiple rules, the decision follows this priority:
1. FIN-008 (duplicate): refused, decided_by "FIN-008"
2. FIN-003 (deadline): refused, decided_by "FIN-003"
3. FIN-001 (meal limit): manager_review, decided_by "" (not an auto-refusal)
4. All pass: approved, decided_by "AUTO-001"

**Why this matters:** Duplicates and late claims are clear violations that can be refused automatically. Being over the meal limit might be justified (a business dinner with a client), so it goes to a person for review.

**Test:** `test_a_duplicate_wins_over_the_deadline` shows a claim that is both duplicate and late is refused with "FIN-008", not "FIN-003".

### FR5: Unknown grade or missing limit
If the employee's grade is not in the meal_limit dict (including empty string ""), the function returns "manager_review" with decided_by "". This follows the principle: anything not clearly fine goes to a person, never to automatic approval.

**Why this matters:** We never guess or assume. If we don't know the limit, a person must decide.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` shows grade="" results in manager_review.

### FR6: Checks list
The function returns a checks list with exactly three dicts, one per rule, in order: FIN-001, FIN-003, FIN-008. Each check has:
- `rule_id`: the rule (e.g., "FIN-001")
- `name`: a short description (e.g., "Meal limit for grade 3")
- `checked`: what was compared in plain words (e.g., "₹2,600 against limit ₹2,500")
- `passed`: True or False

**Why this matters:** The checks list shows the employee and the manager exactly what was verified and why the decision was made. Transparency builds trust.

**Test:** `test_each_check_says_what_was_compared` verifies every check has a `checked` string and a `passed` bool.

## Guardrails (enforced in code)

### G1: Pure function - no side effects
`decide_claim()` has no I/O: no AI call, no file read, no database query, no clock access. Everything it needs arrives as arguments. This makes it fast, testable, and immune to external state.

**Why this is critical for safety:** A pure function can't be influenced by what an AI reads from a receipt or what a user types in a message. The logic is entirely in the code, which means prompt injection attacks are impossible at this layer.

### G2: Deterministic vendor matching
Vendor normalization uses a simple, predictable rule: uppercase and collapse spaces. No fuzzy matching, no AI-based similarity. Two vendor strings either match or they don't, with no ambiguity.

**Why this is critical for safety:** Fuzzy matching could be exploited by slight misspellings ("Café Aroma" vs "Cafe Aroma"). Our rule is strict but fair: humans can see when two vendors are the same, and so can the code.

### G3: Date arithmetic, not string comparison
Dates are parsed to `datetime.date` objects and compared using subtraction. We never compare date strings directly, even though "YYYY-MM-DD" happens to sort correctly.

**Why this is critical for safety:** Date arithmetic handles month/year boundaries correctly. String comparison would fail on edge cases and is fragile to format changes.

## What will not be built

- Currency conversion (all amounts are in INR)
- Partial approvals (a claim is either approved for the full amount or sent to review)
- Multi-level approval chains (manager review is a single step)
- Receipt image validation (that's done in receipt_reader.py, which is given)

## Testing Strategy

- **Unit tests:** `tests/test_module4.py` has 12 tests covering all three rules, boundary conditions, decision priority, and unknown grades. All are pure Python tests with no external dependencies.
- **Integration test:** The manual test with RC-14.png verifies the full flow: upload receipt, confirm, file, see "Approved automatically".
- **Full suite:** `uv run pytest` ensures the new code doesn't break earlier modules.
- **Code quality:** `uv run check.py` checks linting and configuration.
