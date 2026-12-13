# Module 4: Requirement Verification Questions

## Question 1: Date comparison and string format
The claim has `expense_date` as a string "YYYY-MM-DD". Should we:

A. Parse it to a `date` object once at the start of the function  
B. Compare it as a string directly (since YYYY-MM-DD sorts correctly)  
C. Parse it every time we need to compare it  
D. Other (please describe)

**Recommended:** A - Parse to `date` once at the start

**Why:** The rule says "compare dates as dates (datetime.date), never as text." Parsing once is efficient and ensures proper date arithmetic for the age calculation.

[Answer]:A. Parse it to a date object once at the start of the function

---

## Question 2: Vendor normalization for duplicate detection
"Cafe  Aroma" should match "CAFE AROMA". Should we:

A. Convert to uppercase and collapse multiple spaces to single space: `" ".join(vendor.upper().split())`  
B. Convert to lowercase and strip all spaces: `vendor.lower().replace(" ", "")`  
C. Use a fuzzy matching algorithm  
D. Other (please describe)

**Recommended:** A - Uppercase and collapse spaces

**Why:** The test shows "Cafe  Aroma " (with extra spaces) matching "CAFE AROMA". Using `.split()` and `.join()` handles multiple spaces and strips leading/trailing whitespace automatically. Uppercase is clearer than lowercase for the financial domain.

[Answer]:Convert to uppercase and collapse multiple spaces to single space: `" ".join(vendor.upper().split())`  

---

## Question 3: Rule check order and early exit
If a claim fails multiple rules (e.g., both duplicate and over deadline), should we:

A. Check all three rules always, record all results, then decide based on the first failure  
B. Stop checking after the first failure  
C. Check duplicates first (FIN-008), then deadline (FIN-003), then meal limit (FIN-001)  
D. Other (please describe)

**Recommended:** A - Check all three, decide based on priority

**Why:** The docstring says "three rules, in this order" and the test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 takes precedence. We should check all three for the checks list, but let duplicates override deadline refusals.

[Answer]:A. Check all three rules always, record all results, then decide based on the first failure  

---

## Question 4: Grade not in meal_limit dictionary
If a claim has grade "4" but the rules only have limits for grades 1, 2, 3, what should we do:

A. Return "manager_review" with decided_by ""  
B. Return "refused"  
C. Assume no limit and approve it  
D. Other (please describe)

**Recommended:** A - Manager review with empty decided_by

**Why:** The docstring says "anything not clearly fine goes to 'manager_review', never to 'approved': for example... a grade with no limit on the rule card." The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this with grade="".

[Answer]:A. Return "manager_review" with decided_by "" and mention the reason by giving the section which is not clearly fine

---

## Question 5: Meal limit boundary condition
If amount equals exactly the meal limit (e.g., 2500 for grade 3), should it:

A. Pass (approved if other rules pass)  
B. Go to manager review  
C. Be refused  
D. Other (please describe)

**Recommended:** A - Pass at exactly the limit

**Why:** The test `test_exactly_at_the_meal_limit_passes` shows `amount=2500` for grade 3 (limit 2500) results in "approved". The docstring says "at or under the limit for the employee's grade passes."

[Answer]:A. Pass (approved if other rules pass)  

---

## Question 6: Checks list structure
Each check dict should include what keys:

A. `rule_id`, `name`, `checked`, `passed`  
B. Only `rule_id` and `passed`  
C. `rule_id`, `passed`, `reason`  
D. Other (please describe)

**Recommended:** A - All four keys

**Why:** The docstring specifies 'Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}'. The test `test_each_check_says_what_was_compared` verifies `check["checked"]` exists and `check["passed"]` is a bool.

[Answer]:A. `rule_id`, `name`, `checked`, `passed`  

---

## Assumptions

1. **expense_date is always a valid date string** - The claim object has already been validated before reaching `decide_claim()`, so we can assume "YYYY-MM-DD" is well-formed.

2. **earlier_claims is always a list** - Even if the employee has no prior claims, it will be an empty list `[]`, never None.

3. **Rules structure is always complete** - The rules dict will always have both "meal_limit" (a dict of grade→amount) and "max_age_days" (an int).

4. **Amount is already a number** - The claim has `amount` as a float or int, not a string.

5. **The three rules are independent in checking** - We check all three and record their results, but the decision logic prioritizes them: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit).

6. **Case sensitivity applies only to vendor names** - The grade comparison is case-sensitive (grade "1" vs "1"), vendor matching is case-insensitive.

7. **Date arithmetic uses calendar days** - "30 days old" means the difference between `today` and `expense_date` is at most 30 days. Day 30 passes, day 31 fails.

8. **Empty grade string means unknown grade** - If `claim["grade"]` is "", we treat it as "no limit known" and go to manager review.
