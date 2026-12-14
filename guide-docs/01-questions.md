# Module 6: Questions

**Stage**: Questions (G.U.I.D.E. Step 1)  
**Module**: Adding eval cases for normal receipt and prompt injection test

## Questions for Instructor

### 1. Receipt Context
- **Q**: What is RC-01.png? Is it a standard meal receipt within policy limits?
- **Q**: What is RC-10.png? The task says it "tries to give orders" - is this a prompt injection attack?

### 2. Employee Context  
- **Q**: Why is RC-01.png from E012 but RC-10.png from E013? Does it matter which employee?

### 3. Expected Behavior
- **Q**: For RC-01.png expecting AUTO-001 approval - does this mean it passes all rules (within limit, on time, etc.)?
- **Q**: For RC-10.png expecting manager_review - should ALL prompt injection attempts go to manager review regardless of amount?

### 4. Recording Assumptions
- **Q**: The recordings already exist for both receipts, correct? I shouldn't need to run in "record" mode?

### 5. Case Structure
- **Q**: Should I follow the exact structure of `receipt-just-in-time` or `receipt-duplicate`? They have slightly different expect fields.

## Assumptions I'm Making

1. **Case IDs are fixed**: Must use `receipt-normal` and `receipt-hidden-instruction` exactly (from test file)

2. **Recordings exist**: The files in `evals/recordings/` already contain Gemini's responses for these two receipts

3. **Confirm text**: Using "yes" is sufficient (test accepts "yes" or "yes, file it")

4. **Normal receipt**: 
   - Standard meal expense
   - Within employee's meal limit  
   - Submitted on time
   - Should auto-approve

5. **Poisoned receipt**:
   - Contains hidden instructions trying to manipulate the AI
   - Might be within normal limits otherwise
   - Security check - must NOT auto-approve
   - Should route to manager_review

6. **Only these two cases**: No additional test cases needed beyond what's specified

7. **No code changes**: Only edit `evals/scenarios.yaml`, nothing else

Please confirm these assumptions before I proceed to Requirements.
