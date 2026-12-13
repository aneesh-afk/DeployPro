# Module 3b Execution Plan

## Files to change

### 1. `guard.py`
**What:** Fill in the `refusal_for(text, asker_id)` function.

**How:** Use a regular expression to find all staff IDs in the message (pattern: word boundary, E or e, digits, word boundary). Compare each found ID to the asker's ID (case-insensitive). If any differs, return `{"title": "...", "reason": "..."}` explaining the refusal. Otherwise return None.

**Why this order:** The guard must work before the agent, and it's simpler: just pattern matching and a comparison, no async or state management.

### 2. `agent.py`
**What:** Fill in the `answer(session, text, asker_id)` function with a LangGraph StateGraph.

**How:** 
- Define a TypedDict state with: conversation (list of Contents), session, asker_id, tools, reply, steps, counters (ai_calls, input_tokens, output_tokens, total_tokens), and working fields (last_model_result).
- Build three nodes: `model_step` (calls the AI, records the step, updates counters), `tool_step` (calls each requested tool, records steps, builds the tool reply), and START/END.
- Add a routing edge after the model step: if there are tool_calls and ai_calls < 4, go to tool_step; otherwise END.
- Add an edge from tool_step back to model_step.
- Compile and invoke the graph, return the final state's reply, steps, and counters.

**Why this order:** The agent depends on understanding the guard's work (since handler.py calls guard first), and it's more complex: async, state management, graph compilation.

## Tests to write

No new test files needed. The locked tests in `tests/test_module3b.py` already cover all scenarios. If I discover edge cases during implementation, I'll add them in `tests/test_module3b_extra.py`.

## What will not be done

- **No conversation memory:** Each message starts fresh with just the user's question.
- **No questions back to the user:** The agent answers from the tools or says it can't, but never asks follow-up questions.
- **No allow-list:** There's no YAML file of staff IDs the asker may access; the guard only allows the asker's own ID.
- **No streaming:** The reply comes back complete, not token by token.

## Verification steps

After implementation:
1. Run `uv run pytest tests/test_module3b.py` - all 8 tests must pass
2. Run the three manual `ask.py` commands from success criteria
3. Run `uv run check.py` - all lines must pass
4. Test through the chat route with two messages in a row (covered by the pytest suite)

## Dependencies

- `langgraph==1.2.16` (already pinned in pyproject.toml)
- `google-genai` for the types (Content, Part, FunctionCall) used in the conversation
- `mcp` for ClientSession type hints
- All helpers from `model_tools.py` (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step)
