"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Helper to normalize vendor names for duplicate detection
    def normalize_vendor(v: str) -> str:
        return " ".join(v.upper().split())
    
    # Step 1: Parse the expense date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build duplicate detection set
    seen = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Initialize checks list
    checks = []
    
    # Step 3: Check FIN-001 (meal limit)
    meal_limit = rules["meal_limit"].get(claim["grade"])
    if meal_limit is None:
        # Unknown grade - no limit known
        fin001_passed = False
        checked_text = f"grade '{claim['grade']}' (no limit known)"
    else:
        fin001_passed = claim["amount"] <= meal_limit
        checked_text = f"₹{claim['amount']:,.0f} against limit ₹{meal_limit:,.0f}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": f"Meal limit for grade {claim['grade']}" if claim['grade'] else "Meal limit",
        "checked": checked_text,
        "passed": fin001_passed
    })
    
    # Step 4: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense age within deadline",
        "checked": f"{age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    })
    
    # Step 5: Check FIN-008 (duplicate)
    current_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (current_vendor, claim["expense_date"]) in seen
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin008_passed
    })
    
    # Step 6: Decide based on priority
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit)
    if not fin008_passed:
        # Duplicate - refuse
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Late - refuse
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or unknown grade - manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All pass - approve
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
