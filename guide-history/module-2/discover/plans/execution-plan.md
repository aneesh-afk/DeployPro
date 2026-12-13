# Module 2: Execution Plan

## Overview

Fill three functions in two existing files to implement RAG over the Finance handbook. No new files or infrastructure needed; the embedding, indexing, and handler logic are already in place.

## Files to Change

### 1. `build_index.py` - Add rule splitting logic

**Function:** `split_into_rules(text)` (line 70)

**What it does:** Parse the cleaned handbook text into 12 separate rule passages.

**Implementation approach:**
- Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
- For each match, extract rule_id (group 1) and title (group 2)
- Calculate text boundaries: from end of current heading line to start of next heading (or end of file for last rule)
- Extract text between boundaries and strip whitespace
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this order:** The index build depends on this function. Must be working before we can test search.

### 2. `handbook_search.py` - Add search function

**Function:** `search(question)` (line 48)

**What it does:** Find the 5 most similar handbook passages to the question.

**Implementation approach:**
- Call `embed_question(question)` to get question vector
- Call `open_collection()` to get ChromaDB collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the returned dict (keys: `ids`, `distances`, `metadatas`)
- For each result, build a dict with metadata fields plus score = max(0, 1 - distance)
- Return list of passage dicts

**Why this order:** Search must work before we can test ID filtering.

### 3. `handbook_search.py` - Add ID filtering function

**Function:** `found_rule_ids(reply, passages)` (line 61)

**What it does:** Extract rule IDs from reply that the search actually found.

**Implementation approach:**
- Use `re.findall(RULE_ID, reply)` to find all IDs in the reply
- Build a set of passage IDs from `[p["rule_id"] for p in passages]`
- Filter reply IDs to only those in the passage set
- Remove duplicates while preserving first-occurrence order (use dict.fromkeys() or manual tracking)
- Return list of unique IDs in reply order

**Why this order:** This is the final filter that prevents hallucinated IDs from appearing as citations.

## Tests

**Primary test file:** `tests/test_module2.py` (locked, do not modify)

**Test approach:**
1. Run `uv run pytest tests/test_module2.py` after each function is complete
2. First 2 tests check `split_into_rules()`: count and structure
3. Next 2 tests check `search()`: ordering and scoring with fake embedder
4. Last 3 tests check `found_rule_ids()` and integration with handler
5. Live test (marked `@pytest.mark.live`) runs only with RUN_LIVE=1

**Verification commands:**
- `uv run build_index.py` - should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation
- `uv run check.py` - should pass all lines

## What We Will NOT Do

- ❌ Change the given helpers: `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`
- ❌ Modify `handler.py`, `gemini_client.py`, `main.py`, or the UI
- ❌ Change the locked test file `tests/test_module2.py`
- ❌ Alter ChromaDB version (pinned at 1.5.9) or collection configuration
- ❌ Add new dependencies or infrastructure
- ❌ Modify the handbook download or cleaning logic
- ❌ Change how embeddings are generated (task types, model)

## Implementation Order

1. **Split:** Implement `split_into_rules()` in `build_index.py`
   - Run first 2 tests to verify
   
2. **Index:** Run `uv run build_index.py` to create the index
   - Verify it reports "Rules indexed: 12"
   
3. **Search:** Implement `search()` in `handbook_search.py`
   - Run next 2 tests to verify
   
4. **Filter:** Implement `found_rule_ids()` in `handbook_search.py`
   - Run all tests to verify complete integration
   
5. **Verify:** Run all success criteria commands
   - Full test suite
   - Build index
   - Two ask.py scenarios
   - check.py validation

## Edge Cases Handled

- **Empty index:** `search()` returns empty list []
- **No matches:** `found_rule_ids()` returns empty list []
- **Duplicate IDs in reply:** Each ID appears only once in result
- **Hallucinated IDs:** IDs not in passages are excluded
- **Score clamping:** Scores kept in [0, 1] range even if distance > 1
- **Whitespace:** Text is stripped but content preserved exactly
