# Module 3b Requirements: Guard and Agent

## Goal

Add two security and cost controls to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that limits the AI model to 4 calls per message, preventing runaway loops that waste money.

## Functional Requirements

### FR1: Guard refuses questions about other employees
The guard examines each incoming message for staff IDs (pattern: E followed by digits, like E012 or e012, case-insensitive). If the message mentions any staff ID other than the asker's own, the guard returns a refusal with a title and reason. The message never reaches the AI model or any tool.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the model's call count is 0 and steps show only ["refusal"].

### FR2: Guard allows the asker's own ID or no ID
If the message mentions no staff ID, or only the asker's own ID (for example E017 asking "Show me E017's claims"), the guard returns None and the message proceeds to the agent.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` checks three cases: no ID, the asker's own ID in lowercase, and the asker's own ID in uppercase.

### FR3: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with three parts: a model step that calls the AI with the conversation and available tools, a tool step that calls each requested tool and builds the tool reply, and a routing edge that decides whether to loop back to the model or end.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent makes 2 AI calls (one that requests the tool, one that answers), runs the tool, and returns the reply "Your last claim, EXP-0033, is pending."

### FR4: Agent stops after 4 AI calls
The routing edge counts how many times the model has been called. After 4 calls, the agent stops even if the model is still requesting tools. This prevents a confused model from looping indefinitely and spending money.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools (tool_turns=100), and verifies the model's call count is at most 4.

### FR5: Agent returns steps in chronological order
Each AI call adds an "ai" step, each tool call adds a "tool" or "search" step. The returned steps list shows them in the order they happened: AI call 1, tool call, AI call 2, etc.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are ["ai", "tool", "ai"].

### FR6: Agent sums token usage
The agent tracks input_tokens, output_tokens, and total_tokens across all AI calls, summing them into the final result.

**Test:** `test_the_tokens_are_added_up` with a fake model that returns 100 input and 20 output tokens per call, over 2 calls, expects (200, 40, 240).

### FR7: Integration test through the chat route
The agent works when called through the FastAPI chat route, and can handle two messages in a row (each with its own MCP connection).

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to `/api/chat` and verifies both return status 200, mention EXP-0033, and made 2 AI calls each.

## Guardrails (enforced in code)

### G1: Privacy - other employees' data is protected
The guard uses a regular expression to find staff IDs (word boundary, E or e, digits, word boundary). If any found ID differs from the asker's (case-insensitive comparison), the message is refused immediately. This happens in `guard.refusal_for()` before `agent.answer()` is ever called, so no prompt can bypass it.

### G2: Cost - runaway loops are stopped
The agent tracks `ai_calls` in its state. The routing edge reads this counter and forces the END node after 4 calls, regardless of what the model requests. The counter lives in LangGraph state and increments inside the model step (a node), so the edge's routing logic can trust it.

## What will not be built

Conversation memory, questions back to the user, and an allow-list of staff IDs the asker may access are not in this module. They appear in the full build.

## Testing Strategy

- **Unit tests:** `tests/test_module3b.py` covers the guard's pattern matching, the agent's loop logic, step ordering, token counting, and the 4-call limit.
- **Integration test:** The chat route test proves the agent works in the real server with fresh MCP connections.
- **Manual tests:** `ask.py` commands verify: a handbook question cites FIN-001, a claims question mentions only the asker's claim EXP-0033, and a question about another employee is refused with no AI or tool steps.
- **Code quality:** `uv run check.py` ensures no linting or formatting issues.
