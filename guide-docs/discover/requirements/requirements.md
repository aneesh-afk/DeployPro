# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, newest first. The tool enforces data privacy: an employee sees only their own claims, never another employee's.

## Functional Requirements

**FR1: Return the asker's claims only**
The tool reads expense_claims.csv and returns only the rows where employee_id matches the asker. Claims are sorted by expense_date descending (newest first). An employee with no claims, or an unknown employee ID, receives an empty JSON list.

**FR2: Accept no inputs**
The tool's input schema is an empty Pydantic model. The AI model that calls this tool has no way to specify an employee ID in the arguments. This prevents prompt injection attacks where a user asks to see someone else's claims.

**FR3: Read the asker from request metadata**
The tool reads the asker_id from `ctx.request_context.meta.asker_id` using `getattr()`, because meta is an object, not a dictionary. If the asker_id is missing (None), the tool raises an error with a message containing the word "asker", such as "No asker_id in request metadata".

**FR4: Return structured JSON**
Each claim is a JSON object with these fields:
- `claim_id`: string, the claim's unique ID (e.g., "EXP-0033")
- `employee_id`: string, matches the asker
- `expense_date`: string in YYYY-MM-DD format
- `vendor`: string, the vendor name
- `category`: string, expense category (e.g., "meal", "local_conveyance")
- `amount`: integer, amount in rupees
- `status`: string, claim status (e.g., "approved", "pending")
- `submitted_on`: string in YYYY-MM-DD format
- `decided_by`: string, who approved/rejected (may be empty for pending claims)

If any date field (expense_date or submitted_on) is invalid or empty, the tool raises an error rather than returning malformed data.

**FR5: Log to standard error**
The tool logs each call to stderr with the asker_id, following the pattern of `search_handbook`: "get_my_expense_claims called by E012". No output goes to stdout, because the MCP server uses stdout for its protocol.

**FR6: Provide a clear description**
The tool's docstring describes what it returns, the format of each field, and that it takes no input. This description is what the AI model sees when deciding whether to call the tool.

## Guardrails

**G1: Asker isolation is enforced by the system**
The asker_id comes from the desk's handler via mcp_runtime.py, which puts it in the request's _meta. The tool never accepts employee_id as an argument. Even if the AI model is compromised by a prompt injection, it cannot specify whose claims to retrieve.

**G2: No asker means no access**
If the tool is called without an asker_id in _meta, it fails immediately with a clear error. This prevents accidental calls that might return all claims or use a default employee.

**G3: Data integrity is checked**
The tool parses dates to ensure they are valid YYYY-MM-DD format. If the CSV contains a malformed date, the tool raises an error rather than returning incorrect data. This catches data quality issues early.

## Testing

Each requirement is verified by a test in `tests/test_module3a.py`:

- **FR1:** `test_an_employee_sees_only_their_own_claims()` checks E017 sees only EXP-0033. `test_claims_come_newest_first()` checks E012's claims are ordered EXP-0031 then EXP-0027. `test_an_unknown_employee_gets_no_claims()` checks E999 gets an empty list.
- **FR2:** `test_the_tool_takes_no_inputs()` reads the tool's input schema and asserts it has no properties.
- **FR3:** `test_a_call_with_no_asker_is_refused()` calls the tool with empty meta and checks the error message contains "asker".
- **FR4:** `test_each_claim_has_the_described_fields()` checks all eight fields are present and that expense_date is in YYYY-MM-DD format.
- **FR5:** Verified by manual inspection: the logger writes to stderr, and no print() statements appear in the code.
- **FR6:** Verified by manual inspection: the docstring is complete and accurate.

Additionally, `uv run tools_check.py --as E017` and `--as E012` provide end-to-end verification that each employee sees only their own claims.
