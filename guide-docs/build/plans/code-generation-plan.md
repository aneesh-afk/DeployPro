# Module 2: Code Generation Plan

## Step 1: Implement split_into_rules() in build_index.py
- [x] Import `re` at the top (already present, verify)
- [x] Find all rule headings using `re.finditer(RULE_ID_PATTERN, text)`
- [x] Convert matches to list to get positions of all headings
- [x] Loop through matches with index to calculate text boundaries
- [x] For each match:
  - Extract rule_id from group(1) and title from group(2)
  - Find text start: position after the heading line (match.end())
  - Find text end: start of next heading or end of text
  - Extract and strip the text between boundaries
  - Build full_content as f"{rule_id} {title}\n\n{text}"
  - Append dict with rule_id, title, text, full_content to results
- [x] Return list of rule dicts
- [x] Run tests: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

## Step 2: Build the index
- [x] Run `uv run build_index.py` to create the ChromaDB index
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 3: Implement search() in handbook_search.py
- [x] Get question embedding: `embedding = embed_question(question)`
- [x] Open collection: `collection = open_collection()`
- [x] Query ChromaDB: `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results are empty, return [] if so
- [x] Extract lists from results dict: ids[0], distances[0], metadatas[0]
- [x] Loop through results (zip ids, distances, metadatas):
  - Calculate score: `max(0, 1 - distance)`
  - Build passage dict from metadata fields (rule_id, title, text, source)
  - Add score to passage dict
  - Append to passages list
- [x] Return passages list
- [x] Run tests: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

## Step 4: Implement found_rule_ids() in handbook_search.py
- [x] Find all rule IDs in reply: `ids_in_reply = re.findall(RULE_ID, reply)`
- [x] Build set of passage IDs: `found_ids = {p["rule_id"] for p in passages}`
- [x] Filter to keep only IDs that appear in both
- [x] Remove duplicates while preserving first-occurrence order using dict.fromkeys()
- [x] Return list of unique found IDs
- [x] Run tests: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

## Step 5: Run full test suite
- [x] Run all module 2 tests: `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass except live test (which is skipped)
- [x] Record the summary line from pytest output

## Step 6: Verify with ask.py scenarios
- [x] Test meal limit question: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Test hallucinated rule: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

## Step 7: Run validation checks
- [x] Run check.py: `uv run check.py`
- [x] Verify all lines pass
- [x] Record output

## Step 8: Create test report
- [x] Write guide-docs/build/test-report.md with:
  - Pytest summary output
  - build_index.py final line
  - Both ask.py command outputs
  - check.py output
  - Brief summary of results
