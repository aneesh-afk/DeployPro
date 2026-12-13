# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Add the import statement for csv module at the top of server.py
- [x] **Step 2:** Add the import statement for datetime.date to parse dates
- [x] **Step 3:** Add the import statement for Path from pathlib to construct the CSV file path
- [x] **Step 4:** Create the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] **Step 5:** Write a helper function `_read_expense_claims(asker_id: str) -> list[dict]` that:
  - Takes the asker_id as a parameter
  - Constructs the path to data/expense_claims.csv relative to the project root
  - Opens and reads the CSV file with csv.DictReader
  - Filters rows where employee_id matches asker_id
  - Parses expense_date and submitted_on as dates, raising ValueError if invalid
  - Converts amount to integer
  - Sorts the filtered claims by expense_date descending
  - Returns a list of dictionaries with all fields
- [x] **Step 6:** Write the `get_my_expense_claims` function with:
  - The `@mcp.tool()` decorator
  - A Context parameter
  - A comprehensive docstring describing what it returns, each field format, and that it takes no input
- [x] **Step 7:** Inside the function, call `asker_id_from(ctx)` to get the asker_id
- [x] **Step 8:** Check if asker_id is None, and if so raise RuntimeError with message containing "asker"
- [x] **Step 9:** Log the call to logger.info with the asker_id
- [x] **Step 10:** Call the helper function `_read_expense_claims(asker_id)` to get the claims
- [x] **Step 11:** Return the claims as JSON using json.dumps with ensure_ascii=False
- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` to verify all tests pass
- [x] **Step 13:** Run `uv run tools_check.py --as E017` to verify only EXP-0033 is returned
- [x] **Step 14:** Run `uv run tools_check.py --as E012` to verify only E012's claims are returned
- [x] **Step 15:** Run `uv run check.py` to verify linting and type checks pass

## Implementation notes

- The helper function name starts with underscore to signal it's internal
- Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to get the CSV path relative to the server.py file location
- When parsing dates, catch ValueError and re-raise with a clear message about which field failed
- The amount field should be converted to int, not float, since the data shows whole rupees
- Empty decided_by fields should remain as empty strings in the output
- Use logger.info for logging, not print, to ensure output goes to stderr
