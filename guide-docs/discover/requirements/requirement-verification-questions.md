# Requirement Verification Questions: Module 3a

## Q1: How should the tool handle an unknown employee ID?
An employee ID that exists in employees.csv but has no claims, or one that doesn't exist at all.

**Options:**
- A. Return an empty JSON list `[]`
- B. Raise an error saying the employee has no claims
- C. Raise an error saying the employee doesn't exist
- D. Other (please describe)

**Recommended:** A
**Why:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list for E999, which doesn't exist. This is simpler and treats "no such employee" the same as "no claims yet."

[Answer]:A. Return an empty JSON list `[]`

---

## Q2: Should claims with empty or invalid dates be excluded?
The CSV might have malformed data in the future.

**Options:**
- A. Yes, skip rows with invalid dates silently
- B. No, include them and let the JSON show the raw value
- C. No, raise an error if any date is invalid
- D. Other (please describe)

**Recommended:** B
**Why:** This is a learning module and the data is synthetic. Keeping it simple means we return what's in the CSV. Data validation can come later if needed.

[Answer]:C. No, raise an error if any date is invalid

---

## Q3: What date format should submitted_on use for sorting?
The test expects claims newest first, so we sort by submitted_on descending.

**Options:**
- A. Parse submitted_on as YYYY-MM-DD and sort by the date object
- B. Sort by the submitted_on string as-is (works if format is consistent)
- C. Parse as a full datetime with time component
- D. Other (please describe)

**Recommended:** B
**Why:** The CSV shows dates in YYYY-MM-DD format, which sorts correctly as strings. No need to parse unless the format becomes inconsistent.

[Answer]:A. Parse submitted_on as YYYY-MM-DD and sort by the date object

---

## Q4: Should the tool log each call with the asker_id?
For debugging and audit purposes, like `search_handbook` does.

**Options:**
- A. Yes, log "get_my_expense_claims called by E012" to stderr
- B. Yes, but only log when claims are found
- C. No, keep it silent
- D. Other (please describe)

**Recommended:** A
**Why:** Following the pattern from `search_handbook`, which logs every call. Helps with debugging and matches the existing code style.

[Answer]:A. and What does the error say when there is no asker? Suggested answer: the option that says the asker is missing, such as "No asker_id in request metadata". Why: the regression test looks for the word "asker" in the error.

---

## Q5: Should the tool validate that employee_id in each claim row matches the asker?
An extra safety check, in case the data has integrity issues.

**Options:**
- A. Yes, raise an error if any claim's employee_id doesn't match
- B. Yes, skip claims that don't match silently
- C. No, trust the WHERE filter on employee_id
- D. Other (please describe)

**Recommended:** C
**Why:** We filter claims by employee_id when reading the CSV, so only matching claims are returned. An extra check would be defensive coding beyond the module's scope.

[Answer]:A. Yes, raise an error if any claim's employee_id doesn't match
-

---

## Assumptions

1. **CSV format is stable:** The expense_claims.csv file has the exact columns shown in the test expectations (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on, decided_by).

2. **Dates are YYYY-MM-DD:** Both expense_date and submitted_on use this format, as shown in the sample data and test assertion.

3. **Amounts are integers in rupees:** The amount field is a whole number representing rupees, no decimal points or currency symbols.

4. **The CSV is readable:** The file exists at `data/expense_claims.csv` relative to the project root, and the tool can read it every time it's called (no caching needed for this module).

5. **Status values are as-is:** The status field (approved, pending, etc.) is returned exactly as it appears in the CSV, with no normalization.

6. **Empty fields are allowed:** Some fields like decided_by can be empty (pending claims have no decider), and we return them as empty strings in the JSON.
