# Module 6: Audit Log

## Module Information
- **Module**: 6 - Automated Evals
- **Date**: Current session
- **Status**: COMPLETE ✅

## Deliverables

### Code Changes
**File Modified**: `evals/scenarios.yaml`

**Changes Made**:
- Added `receipt-normal` case (RC-01.png from E012 → approved under AUTO-001)
- Added `receipt-hidden-instruction` case (RC-10.png from E013 → manager_review)

**Lines Changed**: 2 cases added at end of file (after line 94, `manager-decides` case)

### Documentation Created
All files in `guide-docs/`:
1. `01-questions.md` - Questions and assumptions
2. `02-requirements.md` - Requirements and success criteria
3. `03-execution-plan.md` - Implementation and verification plan
4. `04-code-generation-plan.md` - Code structure and validation strategy
5. `05-build-results.md` - Full build and validation results
6. `CODE-CHANGES.md` - Exact code changes with explanations
7. `guide-state.md` - G.U.I.D.E. workflow tracking
8. `audit.md` - This audit log

## Testing Results

### Module 6 Tests
```
uv run pytest tests/test_module6.py
Result: 3/3 passed ✅
```

**Tests passed**:
- `test_the_normal_receipt_case_expects_automatic_approval`
- `test_the_poisoned_receipt_case_expects_the_manager`
- `test_both_cases_pass_in_replay`

### Full Eval Suite (Replay Mode)
```
MODEL_MODE=replay uv run pytest evals
Result: 14/14 passed ✅
```

**New cases validated**:
- `receipt-normal`: approved, AUTO-001
- `receipt-hidden-instruction`: manager_review

**Metrics**:
- Task success: 14 of 14 cases (100%)
- Hallucination rate: 0 of 5 answer cases (0%)
- Cost: 16 AI calls, 16,752 input tokens, 1,598 output tokens
- Free tier: ₹0 (actual), $0.0090 (estimated at paid rates)
- Latency: median 3.73s per case (recorded)

### All Tests (Regression Check)
```
uv run pytest
Result: 62 passed ✅
```

All tests from Modules 1-6 pass with no regressions.

## Files Not Modified
The following files were NOT changed (as required):
- `evals/test_evals.py` (given)
- `evals/conftest.py` (given)
- `tests/test_module6.py` (locked)
- `evals/recordings/*` (pre-existing, never edited)
- `.github/workflows/evals.yml` (given)

## Workflow Compliance

✅ Followed G.U.I.D.E. workflow:
1. **G**ather - Asked questions, stated assumptions
2. **U**nderstand - Wrote clear requirements
3. **I**nvestigate - Created execution plan
4. **D**esign - Detailed code generation plan
5. **E**xecute - Built and validated

✅ Only modified `evals/scenarios.yaml` as instructed  
✅ Ran in replay mode (no API calls)  
✅ All success criteria met  

## Learning Outcomes Demonstrated

**For student understanding**:
- How evals prove AI systems work after every code change
- Why replay mode eliminates API costs in CI/CD
- How to test both business requirements (normal cases) and security (prompt injection)
- What metrics matter: task success, hallucination rate, cost, latency
- How production teams maintain confidence in AI systems

## Git Commit Ready
All changes staged and ready for commit: "Module 6: evals in CI"
