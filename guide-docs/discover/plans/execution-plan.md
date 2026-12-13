# Execution Plan: Module 3a

## Files to change

**1. finnacle_mcp_server/server.py**
Add the `get_my_expense_claims` tool after the comment "Module 3a: add the get_my_expense_claims tool below this line."

What will be added:
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A helper function to read and filter claims from data/expense_claims.csv
- The `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - A Context parameter to access request metadata
  - Logic to read asker_id from ctx.request_context.meta
  - Error handling for missing asker_id
  - Date parsing and validation
  - Filtering by employee_id
  - Sorting by expense_date descending
  - JSON serialization of the result

## Tests to run

**Automated tests:**
1. `uv run pytest tests/test_module3a.py` - all 7 tests in the locked test file must pass
2. `uv run check.py` - linting and type checking must pass

**Manual verification:**
1. `uv run tools_check.py --as E017` - should list only EXP-0033
2. `uv run tools_check.py --as E012` - should list only EXP-0031 and EXP-0027

## What will NOT be done

- No changes to mcp_runtime.py, handler.py, or any other existing files
- No changes to the test file tests/test_module3a.py (it's locked)
- No changes to the data files
- No caching of CSV data (read the file fresh on each call)
- No additional tools beyond get_my_expense_claims
- No integration with the chat page yet (that's module 3b)
- No web UI changes

## Order of work

1. Create the empty Pydantic input model
2. Write a helper function to read and filter claims from CSV
3. Write the tool function with @mcp.tool() decorator
4. Test with pytest
5. Test with tools_check.py
6. Run check.py for linting

This is one unit of work: a single tool added to one file.
