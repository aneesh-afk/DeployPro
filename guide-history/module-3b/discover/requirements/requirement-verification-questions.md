# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
When checking for another employee's ID in the guard, should we:

A. Match only the exact pattern `E` followed by digits (like E012, e012)  
B. Match any mention of words like "employee", "staff", "person" followed by an ID  
C. Match only standalone IDs (with word boundaries), not inside other words  
D. Other (please describe)

**Recommended:** A and C combined - Match `E` followed by digits (case-insensitive) with word boundaries to avoid false positives in words like "BEFORE012"

**Why:** The tests show examples like "E012's claims" and "e012's claims", and staff IDs follow the EXXX pattern. Word boundaries prevent matching IDs accidentally embedded in other text.

[Answer]:A. Match only the exact pattern E followed by digits (like E012, e012) the number can be more than 3 digits like E1023 or E10024

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's and E015's claims"), should we:

A. Refuse if ANY mentioned ID is not the asker's  
B. Refuse only if ALL mentioned IDs are not the asker's  
C. Refuse only if the asker's own ID is not mentioned  
D. Other (please describe)

**Recommended:** A - Refuse if any mentioned ID is not the asker's

**Why:** Security first. Even if the asker mentions their own ID alongside another's, they're still trying to access data about another employee.

[Answer]:A. Refuse if ANY mentioned ID is not the asker's

---

## Question 3: Agent loop termination
When the agent reaches MAX_AI_CALLS (4 calls), should we:

A. Return whatever partial answer we have, even if incomplete  
B. Return an empty reply ("") to signal the limit was hit  
C. Return a default message like "I couldn't complete this request"  
D. Other (please describe)

**Recommended:** B - Return an empty reply ("")

**Why:** The test `test_the_agent_stops_after_four_ai_calls` checks that `ai_calls <= 4` but doesn't specify the reply content. The handler.py will convert an empty reply to "I couldn't answer that here. Please contact the Finance team."

[Answer]:C. Return a default message like "I couldn't complete this request"  

---

## Question 4: Tool step recording order
When the model requests multiple tools in one AI call, should we:

A. Record one "ai" step, then one "tool" step per tool called, then back to "ai"  
B. Record one "ai" step, then one combined "tool" step for all tools, then back to "ai"  
C. This scenario won't happen in this module  
D. Other (please describe)

**Recommended:** C - This scenario won't happen in this module

**Why:** Looking at the test `FakeModel`, it only requests one tool at a time (`get_my_expense_claims`). The simple case of alternating ai→tool→ai is what we're building.

[Answer]:A. Record one "ai" step, then one "tool" step per tool called, then back to "ai"  

---

## Question 5: LangGraph state structure
For the agent's StateGraph state, what fields should we track?

A. Only: conversation (list of Contents), reply (str), steps (list), and counters  
B. Also track: last_model_result (dict), tool_calls_pending (list)  
C. Also track: session (ClientSession), asker_id (str), tools (list)  
D. Other (please describe)

**Recommended:** B and C combined - Track conversation, reply, steps, counters, session, asker_id, tools, and working data like last_model_result

**Why:** The state needs the conversation for the model, the session and asker_id to call tools, the tools list for the model, and working fields to pass data between nodes. The reply, steps and counters are what we return.

[Answer]:B and C combined - Track conversation, reply, steps, counters, session, asker_id, tools, and working data like last_model_result

---

## Question 6: Error handling in tool calls
If a tool call fails (raises an exception), should we:

A. Let the exception propagate and fail the whole message  
B. Record the error in the step, pass it to the model as a tool error, let the model try again  
C. Return immediately with an error message  
D. Other (please describe)

**Recommended:** B - Record the error, pass it to the model, let it continue

**Why:** The test shows `tool_step()` can handle errors with `isinstance(result, Exception)`. The model might be able to answer despite one tool failing, or try a different approach. We still respect MAX_AI_CALLS.

[Answer]:Record the error in the step, pass it to the model as a tool error, let the model try again  

---

## Assumptions

1. **Staff IDs are always uppercase E + 3 digits** (E012, E017, etc.) but users may type them in any case (e012, E012).

2. **The model only requests tools that exist** - we don't need to validate tool names against the available tools, as the MCP server will handle unknown tools.

3. **The session and asker_id are valid** - handler.py has already validated the employee before calling agent.answer().

4. **LangGraph 1.2.16 uses TypedDict or Annotated types for state** - we'll define a proper state schema with the fields we need.

5. **The routing edge logic can read state** - even though it can't modify state, it can read fields like ai_calls and tool_calls to decide the next node.

6. **Steps should be recorded as they happen** - each node appends to the steps list in order, so the final result shows the chronological sequence.
