# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**Current state:** The function body has only `raise NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes needed:**
- Add a helper function decorated with `@retry` from tenacity to handle the retry logic with exponential backoff
- Measure total duration from start to end using `time.time()`
- Create the Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- Extract the reply text from `response.text` (or empty string if missing)
- Extract token counts from `response.usage_metadata` fields
- Return dict with `reply`, `usage_metadata`, and `duration`
- Wrap retry logic to catch exceptions after 3 attempts and raise `GeminiAPIError`

**Why this file:** This is the only application code file that needs implementation. All other files are complete and working.

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module1.py` - Runs 7 tests using a fake Gemini client (no API key needed)
  - Tests answer return, token counts, correct parameters, duration measurement, single retry, 3-attempt limit, and live call (skipped)

### Integration tests
- `uv run ask.py "What is FinnacleDesk?" --as E012` - Tests the full flow from CLI through handler to Gemini
  - Verifies real Gemini API call works
  - Verifies token counts are non-zero real values
  - Verifies the response JSON structure

### System verification
- `uv run check.py` - Runs 7 checks covering .env settings, endpoints, Gemini API, LangSmith, and handler function
  - All must show PASS

## What We Will NOT Do

- **Not changing** any given files: `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, or the locked test file `tests/test_module1.py`
- **Not adding** error type discrimination (retry all exceptions, not just specific ones)
- **Not adding** logging inside `call_gemini()` (logging is already configured at module level)
- **Not adding** input validation for message_text or system_instruction (handler already checks for empty messages)
- **Not adding** response validation beyond what naturally fails (empty responses are allowed, missing usage_metadata will raise AttributeError)
- **Not creating** additional test files (the provided tests are sufficient for Module 1)

## Work Units

This is **one unit of work:** implementing the body of `call_gemini()` function. The function is small (~30 lines) and all logic is cohesive - measuring time, calling Gemini with retry, extracting results.

## Order of Implementation

1. Write the helper function with `@retry` decorator
2. Implement `call_gemini()` body:
   - Start timing
   - Call the helper function
   - End timing and calculate duration
   - Build and return the result dict
3. Run tests and verify
