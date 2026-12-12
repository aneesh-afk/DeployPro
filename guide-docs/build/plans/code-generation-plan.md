# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-wrapped helper function
- [x] Define `_call_gemini_with_retry(message_text, system_instruction)` function inside `call_gemini()`
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] Inside the helper: create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why a helper function:** The `@retry` decorator needs to wrap the actual API call. By putting the call in a helper function, we can measure the total duration (including retries) in the outer function.

### Step 2: Implement the main call_gemini() body
- [x] Record start time with `start_time = time.time()`
- [x] Wrap the helper call in a try/except block
- [x] In the try block: call `_call_gemini_with_retry(message_text, system_instruction)`
- [x] In the except block: catch any Exception and raise `GeminiAPIError` with a brief message like "Gemini API failed after 3 attempts"
- [x] After successful call: calculate `duration = time.time() - start_time`

**Why try/except here:** The tenacity decorator will retry 3 times, then let the exception through. We catch it and convert it to `GeminiAPIError` as required.

### Step 3: Extract and return the response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build the usage_metadata dict with keys: `input_tokens`, `output_tokens`, `total_tokens`
- [x] Return dict with keys: `reply`, `usage_metadata`, `duration`

**Why direct attribute access:** We want to fail fast if usage_metadata is missing (Guardrail G2). Using direct dot notation without try/except will raise AttributeError if fields are missing.

### Step 4: Run the test suite
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass
- [x] Check that the output shows "7 passed" (the live test is skipped)
- [x] If any test fails, review the error and fix the code

### Step 5: Test with real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the response JSON contains:
  - A non-empty `reply` field
  - A `usage` object with `input_tokens`, `output_tokens`, `total_tokens` all greater than 0
  - A `steps` array with the AI call step

### Step 6: Run the full system verification
- [x] Run `uv run check.py`
- [x] Verify all 7 checks show PASS
- [x] If any check fails, review and fix

## Code Structure

The final implementation will look like:

```python
@traceable(...)  # This line stays as-is
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Docstring stays as-is
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_gemini_with_retry(msg, instruction):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=msg,
            config=types.GenerateContentConfig(system_instruction=instruction)
        )
        return response
    
    start_time = time.time()
    
    try:
        response = _call_gemini_with_retry(message_text, system_instruction)
    except Exception as e:
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {type(e).__name__}")
    
    duration = time.time() - start_time
    
    reply = response.text if hasattr(response, 'text') else ""
    
    usage_metadata = {
        "input_tokens": response.usage_metadata.prompt_token_count,
        "output_tokens": response.usage_metadata.candidates_token_count,
        "total_tokens": response.usage_metadata.total_token_count
    }
    
    return {
        "reply": reply,
        "usage_metadata": usage_metadata,
        "duration": duration
    }
```

## Verification Checklist

After implementation, verify:
- The `@traceable` decorator line above `call_gemini()` is unchanged
- The function signature and docstring are unchanged
- All imports at the top of the file are already present (no new imports needed)
- The `time` module is already imported
- No changes to any other files
