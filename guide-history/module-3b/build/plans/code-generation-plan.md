# Module 3b Code Generation Plan

## Step 1: Implement `guard.refusal_for()` in guard.py
- [x] Import `re` for regular expressions
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3,}\b'` (word boundary, E or e, 3 or more digits, word boundary)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Convert the asker_id to uppercase for comparison
- [x] Loop through found IDs: if any (uppercased) differs from asker_id, return a refusal dict
- [x] The refusal dict has two keys: `"title"` (e.g., "Cannot access other employees' data") and `"reason"` (e.g., "You can only view your own expense claims and information.")
- [x] If no problematic IDs found, return None
- [x] Test: Run `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own`

## Step 2: Define the state schema for the agent in agent.py
- [x] Import TypedDict from typing
- [x] Import types from google.genai (Content, Part)
- [x] Import ClientSession from mcp
- [x] Define `AgentState` as a TypedDict with these fields:
  - `conversation`: list (the Content objects for Gemini)
  - `session`: ClientSession (passed through, not serialized)
  - `asker_id`: str (passed through)
  - `tools`: list[dict] (the tool schemas)
  - `reply`: str (the model's final answer text)
  - `steps`: list[dict] (the "What I did" records)
  - `ai_calls`: int (how many times the model was called)
  - `input_tokens`: int (sum across all AI calls)
  - `output_tokens`: int (sum across all AI calls)
  - `total_tokens`: int (sum across all AI calls)
  - `tool_calls_pending`: list (the FunctionCall objects from the last model response)

## Step 3: Implement the `model_step` node
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to the conversation
- [x] Increment `ai_calls` by 1
- [x] Add the usage_metadata tokens to the state's counters
- [x] Append an ai_step() dict to the steps list
- [x] Store the tool_calls in `tool_calls_pending`
- [x] Store the text in `reply` (this will be the final answer if no more tools)
- [x] Return the updated state

## Step 4: Implement the `tool_step` node
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Loop through each tool call in `tool_calls_pending`
- [x] For each tool call, time the call with `time.time()`, call `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`, catching exceptions
- [x] Store the result (or exception) and append a tool_step() dict to the steps list
- [x] Build a list of (call, result_or_exception) tuples
- [x] Call `tool_reply(calls_and_results)` to get the Content with tool responses
- [x] Append that Content to the conversation
- [x] Clear `tool_calls_pending` to empty list
- [x] Return the updated state

## Step 5: Implement the routing edge logic
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return END
- [x] If `state["tool_calls_pending"]` is not empty, return "tools"
- [x] Otherwise return END

## Step 6: Build and compile the StateGraph
- [x] Import StateGraph and END from langgraph.graph
- [x] In the `answer()` function, call `await list_tools(session)` to get the tool schemas
- [x] Initialize the state dict with: conversation starting with the user's message (Content with role="user", parts=[Part(text=text)]), session, asker_id, tools, reply="", steps=[], all counters at 0, tool_calls_pending=[]
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set the entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 7: Invoke the graph and return the result
- [x] Call `final_state = await app.ainvoke(initial_state)`
- [x] Build the return dict with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`
- [x] Add `tool_results`: a list of dicts `{"name": ..., "data": ...}` built by looking at the steps and matching tool calls to their results (store this during tool_step by appending to a separate list in state)
- [x] Return the dict

## Step 8: Add tool_results tracking to state and tool_step
- [x] Add `tool_results`: list[dict] to the AgentState TypedDict
- [x] Initialize it as empty list in the initial state
- [x] In tool_step, after calling each tool, append `{"name": call.name, "data": result}` to `state["tool_results"]` (even if result is an exception, store the exception for now, then filter or format it in the return)
- [x] Actually, check the test: it expects `result["tool_results"]` to be a list of dicts with "name" and "data", where data is the actual tool's return value (not an exception). So only append if the call succeeded.

## Step 9: Import time module for timing tool calls
- [x] Add `import time` at the top of agent.py

## Step 10: Run the tests and verify
- [x] Run `uv run pytest tests/test_module3b.py -v` and check all 8 tests pass
- [x] If any test fails, read the error, understand what's wrong, and fix it
- [x] Run the manual ask.py commands
- [x] Run `uv run check.py`

## Notes for implementation

- **State changes only in nodes:** The routing edge (`should_continue`) must only read state and return a string. It cannot modify state.
- **Use the given helpers:** Import and call `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, and `tool_step` from model_tools.
- **Keep conversation immutable-ish:** Each node creates a new list when appending to conversation, or just appends in place (LangGraph handles the state merging).
- **Tool results for citations:** The handler.py needs `tool_results` to find handbook citations, so make sure we're storing the right structure.
