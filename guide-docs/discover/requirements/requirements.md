# Module 2: Requirements

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of Gemini's general knowledge. The desk must show only rules that the search actually found as sources, never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into rule passages

**Requirement:** `split_into_rules(text)` splits the cleaned handbook into one passage per rule, using the given `RULE_ID_PATTERN` to find each rule's heading.

**Details:**
- Each rule has: `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the content), and `full_content` = `f"{rule_id} {title}\n\n{text}"` (what gets embedded)
- A rule's text runs from the end of its heading line to the start of the next heading (or end of file)
- Strip leading and trailing whitespace from the extracted text block
- Return rules in handbook order

**Test:** The saved handbook splits into exactly 12 rules. Rule FIN-001 has title "Meals", its text contains "2,500", and doesn't contain "FIN-003".

### FR2: Search handbook by semantic similarity

**Requirement:** `search(question)` returns the TOP_K (5) handbook passages closest to the question by meaning, best match first.

**Details:**
- Use `embed_question(question)` to get the question vector
- Use `open_collection()` to get the ChromaDB collection
- Query the collection with the question embedding
- Each returned passage includes: `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0 to 1)
- Score = max(0, 1 - cosine_distance) to clamp within [0, 1] range
- Return full precision scores (no rounding)
- Return empty list [] if no results

**Test:** With a fake embedder pointing at FIN-003, that rule comes first with score > 0.99. All scores are between 0 and 1, sorted descending.

### FR3: Extract only found rule IDs from reply

**Requirement:** `found_rule_ids(reply, passages)` returns the rule IDs that both appear in the reply AND were found by the search, in the order the reply first mentions them.

**Details:**
- Find all rule IDs in the reply using the `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`)
- Filter to only those IDs that appear in `passages` (compare `rule_id` field)
- Keep each ID only once, at its first occurrence position
- Return in reply order, not search order
- Plain Python only; no AI call

**Test:** Reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)." with passages [FIN-001, FIN-003] returns ["FIN-001"] only. FIN-099 is excluded because the search never found it.

## Guardrails

### G1: Never show hallucinated rule IDs as sources

**Guardrail:** A rule ID that Gemini mentions but the search didn't find must never appear in the citations list.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the actual search results. Only matching IDs are returned. `handler.py` builds citations from this filtered list.

**Test:** When the reply cites FIN-099 (made-up) and FIN-001 (found), only FIN-001 appears in citations.

### G2: Preserve rule content exactly as cleaned

**Guardrail:** Each rule's text must be exactly what appears in the cleaned handbook between its heading and the next heading, with only leading/trailing whitespace removed.

**How enforced:** `split_into_rules()` captures text between consecutive headings directly, applying only `.strip()`. No further content modification.

**Test:** FIN-001's text contains "2,500" (the actual limit) and stops before "FIN-003" (the next rule).

### G3: Score accuracy within valid range

**Guardrail:** Every similarity score must be between 0.0 and 1.0 inclusive, never negative or above 1.

**How enforced:** Score calculation uses `max(0, 1 - distance)` to clamp negative values to 0.

**Test:** All scores in test results satisfy `0.0 <= score <= 1.0`.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Split into 12 rules | `test_the_handbook_splits_into_its_12_rules()` - count and unique IDs |
| FR1: Rule structure | `test_each_rule_has_its_id_title_and_text()` - check FIN-001 fields |
| FR2: Best match first | `test_the_closest_rule_comes_first()` with fake embedder → FIN-003 first |
| FR2: Score range and order | `test_passages_are_best_first_with_all_their_fields()` - scores descending, 0-1 |
| FR3: Filter found IDs | `test_only_rule_ids_the_search_found_are_kept()` - FIN-001 kept, FIN-099 dropped |
| G1: No hallucinated sources | `test_a_made_up_rule_is_never_shown_as_a_source()` - FIN-099 not in citations |
| G2: Text preservation | `test_each_rule_has_its_id_title_and_text()` - "2,500" present, "FIN-003" absent |
| G3: Score validity | `test_passages_are_best_first_with_all_their_fields()` - `all(0.0 <= s <= 1.0)` |

Additional verification:
- `uv run build_index.py` ends with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
- `uv run check.py` passes all checks
