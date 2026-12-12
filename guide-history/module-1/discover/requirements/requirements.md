# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to connect FinnacleDesk to Google's Gemini API, enabling the help desk to answer employee questions reliably while tracking costs through accurate token counts.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function takes a message text and system instruction, calls Gemini's API using `genai.Client` and `generate_content()`, and returns the answer text. If the response has no text, return an empty string.

**Test:** `test_it_returns_the_answer()` verifies the reply field contains Gemini's answer text.

### FR2: Return real token counts from the response
Read token counts from the response's `usage_metadata` fields: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. Never estimate or invent these numbers - LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts()` verifies the usage_metadata dict contains the exact counts from Gemini's response.

### FR3: Retry failed calls with exponential backoff
When a call fails with any exception, retry up to 3 attempts total (not 3 retries after the first attempt). Use exponential backoff: wait 1 second before the second attempt, 2 seconds before the third. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried()` verifies that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before giving up.

### FR4: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a brief message. The handler will convert this into a friendly reply telling the employee to try again later.

**Test:** `test_it_gives_up_after_three_attempts()` verifies GeminiAPIError is raised after 3 failed attempts.

### FR5: Measure total duration including retries
Track the total time from function entry to exit, including all retry waits and attempts. Return this as the `duration` field in seconds (float).

**Test:** `test_it_reports_how_long_the_call_took()` verifies duration is a non-negative number.

### FR6: Send the system instruction correctly
Pass the system instruction to Gemini using `types.GenerateContentConfig(system_instruction=system_instruction)` as the config parameter.

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the config contains the system instruction.

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` via `os.getenv()`. The key must never be printed to logs, written to files, or included in error messages. Let the genai.Client library handle key validation - it will raise its own clear error if the key is missing or invalid.

**Enforcement:** The key is loaded from `.env` by the existing `load_dotenv()` call. The finish checklist includes a grep search of staged files to ensure no keys are committed.

### G2: Fail fast on missing token counts
If the response is missing `usage_metadata` or the token count fields, let the code raise an AttributeError. This surfaces the problem immediately during testing rather than silently sending wrong data to LangSmith.

**Enforcement:** Direct attribute access (e.g., `response.usage_metadata.prompt_token_count`) without try/except will raise an exception if fields are missing. The test suite verifies correct token counts are returned.

### G3: No changes to given files
Only `gemini_client.py` changes (specifically the body of `call_gemini()`). The locked test file `tests/test_module1.py` and all other given files remain unchanged.

**Enforcement:** Execution plan specifies only gemini_client.py changes. Code generation plan includes checkboxes for each change, and the finish checklist verifies only the expected file is modified.

## Success Criteria
1. All tests in `tests/test_module1.py` pass (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. `uv run check.py` shows PASS on every line
4. No API keys appear in staged files before commit
