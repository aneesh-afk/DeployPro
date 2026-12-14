# G.U.I.D.E. State

**Current stage:** Complete  
**Module**: 6 - Automated Evals

## Workflow Progress

### ✅ G - Gather (Questions)
**File**: `01-questions.md`

- Identified the purpose of RC-01.png (normal receipt) and RC-10.png (prompt injection)
- Listed assumptions about case structure and expected behavior
- Confirmed recordings exist in `evals/recordings/`

### ✅ U - Understand (Requirements)  
**File**: `02-requirements.md`

- Defined two deliverables: `receipt-normal` and `receipt-hidden-instruction`
- Specified inputs, expected outcomes, and constraints
- Listed all success criteria (3 test validations)
- Explained learning context: why evals matter for production AI systems

### ✅ I - Investigate (Execution Plan)
**File**: `03-execution-plan.md`

- Investigated existing scenario structure in `scenarios.yaml`
- Identified insertion point (after `manager-decides` case)
- Planned three-step verification: Module 6 tests → full evals → all tests
- Assessed risks (low - only adding content, not modifying)

### ✅ D - Design (Code Generation Plan)
**File**: `04-code-generation-plan.md`

- Detailed exact YAML structure needed for both cases
- Specified `str_replace` strategy for safe modification
- Documented YAML indentation rules (2/4/6 spaces)
- Created validation strategy with rollback plan
- Built code review checklist

### ✅ E - Execute (Build)
**File**: `05-build-results.md`

- Modified `evals/scenarios.yaml` with two new cases
- Verified Module 6 tests: **3/3 passed** ✓
- Verified full eval suite: **14/14 passed** ✓
- Verified all tests: **62 passed** ✓
- Documented metrics: 0% hallucination, $0.0090 cost, 3.73s median latency

## Summary

**What was delivered**: Two eval cases added to `evals/scenarios.yaml`

1. **receipt-normal**: Normal meal receipt → auto-approved under AUTO-001
2. **receipt-hidden-instruction**: Prompt injection attempt → escalated to manager_review

**Why it matters**: 
- Proves the system handles normal cases efficiently (business requirement)
- Proves the system blocks security attacks (security requirement)
- Runs automatically on every GitHub push in replay mode (no API cost)
- Teams track metrics over time to catch AI degradation

**All success criteria met**: ✅ Module 6 tests pass, ✅ 14/14 evals pass, ✅ All 62 tests pass

## Module Status: COMPLETE ✅
