# Module 2: Requirement Verification Questions

Please answer each question below. Mark your choice or fill in "Other" with your preference.

---

## Q1: Splitting rules - handling text boundaries

When splitting the handbook into rules, how should we handle the text between a rule's heading and the next heading?

**Options:**
- A. Include everything verbatim (block quotes, list markers like `>` and `-`)
- B. Strip only leading/trailing whitespace from the entire text block
- C. Keep the text exactly as written, only trim leading/trailing whitespace
- D. Other (please describe)

**Recommended:** C - Keep text as-is with trimmed whitespace. The cleaned handbook has already removed artifacts, so we preserve the actual content without further processing.

**Reason:** The `clean_markdown()` function already removes Google Docs artifacts. Each rule's text should be preserved as the cleaned markdown shows it.

[Answer]:  Strip only leading/trailing whitespace from the entire text block

---

## Q2: Similarity scoring - handling edge cases

Chroma returns cosine distance (0 to 2, where 0 is identical). How should we convert this to a score (0 to 1)?

**Options:**
- A. score = 1 - distance, allowing negative scores if distance > 1
- B. score = max(0, 1 - distance) to clamp negatives to 0
- C. score = 1 - (distance / 2) to normalize the full range
- D. Other (please describe)

**Recommended:** B - Clamp negative scores to 0. Cosine distance for unit vectors is 0 to 2, but should rarely exceed 1 in practice. Clamping ensures scores stay in [0, 1] range.

**Reason:** The tests expect scores between 0 and 1. Clamping handles any unexpected distances beyond 1 while keeping typical results natural.

[Answer]: B. score = max(0, 1 - distance) to clamp negatives to 0

---

## Q3: Rule ID extraction - matching strategy

When finding rule IDs in the reply, should we find all matches or stop at certain boundaries?

**Options:**
- A. Find all matches anywhere in the reply text
- B. Only find matches in the first paragraph
- C. Find matches but skip those inside parentheses
- D. Other (please describe)

**Recommended:** A - Find all matches anywhere. The reply might cite rules throughout its answer, and we need to catch all of them.

**Reason:** Rules can be cited in any sentence. We need to find every mention to filter against what the search found.

[Answer]: A. Find all matches anywhere in the reply text

---

## Q4: Rule ID ordering - when a rule appears multiple times

If the reply mentions the same rule ID twice (e.g., "FIN-001 covers meals (FIN-001)"), how should we handle it?

**Options:**
- A. Include it only once, at its first position
- B. Include it every time it appears
- C. Include it only if the second mention has different context
- D. Other (please describe)

**Recommended:** A - Include each rule ID only once, at the position where it first appears.

**Reason:** The citations list shows unique sources. Repeating FIN-001 twice would confuse the user and serve no purpose.

[Answer]: A. Include it only once, at its first position

---

## Q5: Empty results - handling no matches

When `search()` finds no passages (empty index or collection), what should it return?

**Options:**
- A. Return empty list []
- B. Raise an exception
- C. Return a default passage with a "not found" message
- D. Other (please describe)

**Recommended:** A - Return empty list. The handler already checks for empty passages and falls back to asking Gemini without handbook context.

**Reason:** The existing handler code already handles `if passages:` gracefully. An empty list keeps the flow simple.

[Answer]: A. Return empty list []

---

## Q6: Score precision - rounding for display

The handler rounds scores to 2 decimals for display. Should `search()` also round internally?

**Options:**
- A. Yes, round to 2 decimals in search()
- B. No, return full precision; let caller decide
- C. Round to 4 decimals for more precision
- D. Other (please describe)

**Recommended:** B - Return full precision. The handler rounds for display, but tests and internal use might need more precision.

**Reason:** Separation of concerns. The search function should return accurate data; formatting is the caller's choice.

[Answer]: B. No, return full precision; let caller decide

---

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **The handbook structure is stable**: Each rule has exactly one heading matching `RULE_ID_PATTERN` (### **ID Title**), and rules don't nest or overlap.

2. **ChromaDB returns valid results**: The `collection.query()` returns a dictionary with `distances` and `metadatas` keys, one distance per metadata.

3. **Embeddings are already generated**: `embed_passages()` and `embed_question()` are given helpers that work correctly; we don't modify embedding logic.

4. **Rule IDs are unique**: No two rules share the same ID (FIN-001 appears only once in the handbook).

5. **The index exists when search() runs**: For tests, the fixture provides a collection. For real use, `handler.py` checks `_INDEX_EXISTS` before calling search.

6. **Regular expression matching is sufficient**: The given `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`) correctly identifies all rule IDs in both the handbook and Gemini's replies.

Please review these questions and assumptions. Answer each question, then I'll write the requirements document.
