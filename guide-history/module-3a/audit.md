# Audit Trail: Module 3a

## Start, 2026-12-13T05:11:07Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the G.U.I.D.E. workflow, the existing MCP server pattern, the test file, and the data files.
**Decision:** Starting module 3a. Creating guide-state.md and moving to Requirements stage.

## Requirements, 2026-12-13T05:23:42Z
**Student said:** "proceed"
**Done:** Wrote requirement-verification-questions.md with 5 questions and assumptions. Student answered: empty list for unknown employees (A), raise error for invalid dates (C), parse dates for sorting (A), log to stderr with "asker" in error (A), validate employee_id matches (A).
**Decision:** Requirements document approved. Moving to Execution plan.

## Execution Plan, 2026-12-13T05:31:25Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md specifying changes only to finnacle_mcp_server/server.py, the tests to run, and what will not be done.
**Decision:** Execution plan approved. Moving to Code generation plan.

## Execution Plan Correction, 2026-12-13T05:33:52Z
**Student said:** "Sorting should be based by expense date descending"
**Done:** Corrected both execution-plan.md and requirements.md to sort by expense_date descending instead of submitted_on.
**Decision:** Correction applied. Ready to proceed to Code generation plan.

## Code Generation Plan, 2026-12-13T05:35:07Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md with 15 steps including imports, Pydantic model, helper function, tool function, and all test runs.
**Decision:** Code generation plan ready for approval.

## Code and Test Run, 2026-12-13T05:37:21Z
**Student said:** "proceed"
**Done:** Implemented get_my_expense_claims tool in server.py with empty Pydantic model, helper function to read CSV and filter by asker_id, date parsing and validation, sorting by expense_date descending, and proper error handling. All tests passed: pytest (7/7), tools_check.py for E017 and E012, and check.py (8/8).
**Decision:** Code and tests complete. Ready for student approval and manual verification.

## Finish, 2026-12-13T06:05:21Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-state.md to Finish stage. Running git add -A and checking for keys before commit.
**Decision:** Preparing final commit.
