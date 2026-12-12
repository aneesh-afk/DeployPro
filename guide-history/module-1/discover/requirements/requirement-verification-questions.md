# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on transient failures
When Gemini returns a temporary error (like "503 Service Unavailable" or "429 Too Many Requests"), should the function:

**A.** Retry immediately with no delay between attempts  
**B.** Wait a fixed 2 seconds between each retry  
**C.** Use exponential backoff (wait 1s, then 2s, then 4s) ✓ **Recommended**  
**D.** Other (please describe)

**Why C is recommended:** Exponential backoff is the standard pattern for API retries. It gives the overloaded service time to recover while avoiding thundering herd problems. The task specifies `wait_exponential(multiplier=1, min=1, max=4)` which does exactly this.

**[Answer]:Use exponential backoff (wait 1s, then 2s, then 4s)**

---

## Question 2: What counts as a retriable error?
When should the function retry versus immediately raise GeminiAPIError?

**A.** Retry on any exception from Gemini  
**B.** Retry only on network/timeout errors; fail immediately on authentication or quota errors  
**C.** Retry on all exceptions (simplest, matches the test's RuntimeError) ✓ **Recommended**  
**D.** Other (please describe)

**Why C is recommended:** The test suite uses generic RuntimeError to simulate failures, and Module 1's focus is learning the basics. Distinguishing error types can come in a later module when you learn error handling patterns.

**[Answer]:Retry on all exceptions (simplest, matches the test's RuntimeError)** 

---

## Question 3: What happens when Gemini returns an empty response?
If the API call succeeds but `response.text` is empty or missing:

**A.** Return an empty string "" for the reply field ✓ **Recommended**  
**B.** Raise GeminiAPIError("Empty response from Gemini")  
**C.** Retry up to 3 times, treating it as a failure  
**D.** Other (please describe)

**Why A is recommended:** The docstring says `reply: the answer's text ("" if there is none)`, explicitly allowing empty replies. The handler will display whatever comes back, and the employee can ask again if needed.

**[Answer]:Return an empty string "" for the reply field**

---

## Question 4: Duration measurement scope
The `duration` field should measure:

**A.** Only the final successful API call  
**B.** The total time including all retry attempts ✓ **Recommended**  
**C.** The average time per attempt  
**D.** Other (please describe)

**Why B is recommended:** From the user's perspective, "how long did this take?" includes waiting through retries. The docstring says "the seconds the call took, including any retries," making this explicit.

**[Answer]:The total time including all retry attempts**

---

## Question 5: Token count source
The function must read token counts from the response's `usage_metadata`. If that field is missing or malformed:

**A.** Return zeros for all token counts  
**B.** Let the code raise an exception (fail fast) ✓ **Recommended**  
**C.** Retry the call up to 3 times  
**D.** Other (please describe)

**Why B is recommended:** The test expects specific token counts (12, 5, 17). Missing usage_metadata means something is fundamentally wrong with the API response. Failing fast helps you discover and fix the problem during testing rather than silently returning wrong data to LangSmith.

**[Answer]:Let the code raise an exception** 

---

## Question 6: API key validation
When should the function check if the GEMINI_API_KEY is set?

**A.** Check at module import time and fail if missing  
**B.** Check inside call_gemini() before making the request  
**C.** Let genai.Client() handle it (raises its own error if key is missing) ✓ **Recommended**  
**D.** Other (please describe)

**Why C is recommended:** The Google genai library already validates the API key and raises clear errors. We don't need to duplicate that logic. The function's job is to call Gemini, not to validate configuration.

**[Answer]:Let genai.Client() handle it (raises its own error if key is missing)** 

---
