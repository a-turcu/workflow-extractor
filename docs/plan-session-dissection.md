# Session Dissection (Layer 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a `dissect` subcommand that reads session store turns, formats them for LLM consumption, and produces one structured markdown dissection per session.

**Architecture:** Two-mode pipeline:
1. **Prompt-generation mode** (Python CLI): reads session store → formats turns → writes `{session_id}.prompt.md` files to a prompt directory. No LLM involved.
2. **Agent-mediated mode** (Copilot skill): the agent reads each prompt file, produces the dissection, writes final `{session_id}.md` to `dissections/`.

The CLI does NOT call an LLM API. The Copilot agent IS the LLM — when the skill is triggered, the agent iterates over prompt files and produces dissections in-session.

**Tech Stack:** Python 3.11, sqlite3, argparse (existing CLI pattern), pytest

**Constraints:**
- Process one session per LLM prompt (never batch multiple sessions into one context)
- Warn/truncate if formatted turns exceed 50K chars per session
- Existing CLI (`python -m workflow_extractor.cli --json`) must continue working unchanged
- Single source of truth for the prompt template: `prompts/dissect-session.md` (loaded by Python)

---

### Task 1: Session Turn Formatter

Creates the module that reads raw turns from the session store and formats them into LLM-ready input: user messages verbatim, agent reasoning preserved, tool calls as shorthand.

**Files:**
- Create: `src/workflow_extractor/format_turns.py`
- Test: `src/tests/test_format_turns.py`

- [ ] **Step 1: Write failing tests for turn formatting**

Tests to write in `src/tests/test_format_turns.py`:

1. `test_user_message_verbatim` — user messages appear as `Turn N [user]: <message>`
2. `test_agent_reasoning_extracted` — agent prose outside of XML tool-call blocks is preserved as `Turn N [agent reasoning]: <text>`
3. `test_tool_calls_as_shorthand` — `<invoke name="edit"><parameter name="path">src/auth.py</parameter>` becomes `Turn N [agent actions]: edit(src/auth.py)`
4. `test_tool_outputs_stripped` — content inside `<function_results>` is not included
5. `test_skill_context_noted` — `<skill-context name="brainstorming">` produces a note like `[skill invoked: brainstorming]`
6. `test_multiple_tools_in_one_turn` — multiple invocations listed comma-separated
7. `test_empty_user_message_skipped` — turns with empty user_message don't produce a user line

Function signature: `format_session_turns(turns: list[dict]) -> str`

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd src && python -m pytest tests/test_format_turns.py -v`
Expected: FAIL — module not found

- [ ] **Step 3: Implement `format_session_turns`**

Logic:
- For each turn, parse `user_message` and `assistant_response`
- User message: output verbatim (skip if empty or starts with `<skill-context`)
- If user_message contains `<skill-context name="X">`, note it as `[skill invoked: X]`
- Assistant response: use regex to separate:
  - Reasoning text: everything NOT inside `<function_calls>`, `<invoke>`, `<function_results>` XML blocks
  - Tool shorthand: extract `invoke name="X"` + first `parameter name="path"` or `parameter name="command"` values
  - Strip `<function_results>...</function_results>` entirely
- If formatted output for one session exceeds 50K chars, truncate assistant reasoning (keep first 200 chars per turn) and add a `[truncated]` marker
- Output format per turn:
  ```
  Turn 0 [user]: fix the memory leak
  Turn 1 [agent reasoning]: Let me investigate the batch iterator...
  Turn 1 [agent actions]: view(src/batch_iter.py), grep("memory", src/)
  ```

**Parsing robustness:** Use a conservative approach — if XML parsing fails for a turn, include the raw text with a `[parse warning]` marker rather than crashing. Add tests for:
- Multiline `<function_calls>` blocks
- Multiple `<invoke>` blocks with parameters
- Assistant reasoning before/between/after tool calls
- Malformed/partial XML

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd src && python -m pytest tests/test_format_turns.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/workflow_extractor/format_turns.py src/tests/test_format_turns.py
git commit -m "feat: add turn formatter for LLM-ready session input"
```

---

### Task 2: Dissection Prompt Template

Creates the prompt that the LLM receives to produce a dissection from formatted turns.

**Files:**
- Create: `src/workflow_extractor/dissect_prompt.py`
- Test: `src/tests/test_dissect_prompt.py`

- [ ] **Step 1: Write failing tests for prompt construction**

Tests:
1. `test_prompt_contains_formatted_turns` — the formatted turns string appears in the prompt
2. `test_prompt_contains_instructions` — prompt asks for summary, category, skeleton, skill flow
3. `test_prompt_contains_session_metadata` — project name, branch, duration, file count included

Function signature: `build_dissect_prompt(formatted_turns: str, metadata: dict) -> str`

- [ ] **Step 2: Run tests to verify they fail**

- [ ] **Step 3: Implement `build_dissect_prompt`**

The prompt template should instruct the LLM to produce:
```markdown
# Session: <title>
**Category:** <1-2 situational tags>
**Skills:** <list with turn numbers>
**Agents:** <list with turn numbers and context>
**Flow:** <brief description of skill/agent transitions>

## Skeleton
1. user: <one-line description of what they did>
2. agent: <one-line description of what it did>
...
```

Key instructions in the prompt:
- Category should be situational (greenfield feature, production debugging, legacy refactor, CI fix, design/planning, exploration, data processing)
- Skeleton lines are free-form but concise (one line each)
- Highlight notable moments naturally without forced taxonomy
- Skill/agent flow should describe relationships (what triggered what)

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Commit**

```bash
git add src/workflow_extractor/dissect_prompt.py src/tests/test_dissect_prompt.py
git commit -m "feat: add dissection prompt template"
```

---

### Task 3: Dissect CLI Subcommand

Adds a `dissect` subcommand to the existing CLI that reads sessions, formats turns, and writes prompt files. Existing CLI behavior (`--json`, `--output-dir`) is preserved unchanged.

**Files:**
- Modify: `src/workflow_extractor/cli.py` (add subcommand via subparsers, preserve backward compat)
- Create: `src/workflow_extractor/dissect.py` (orchestration logic)
- Test: `src/tests/test_dissect.py`

- [ ] **Step 1: Write failing tests for dissect orchestration**

Tests:
1. `test_dissect_reads_session_from_db` — given a session ID, reads turns from fixture DB
2. `test_dissect_produces_formatted_output` — output contains formatted turns + prompt
3. `test_dissect_includes_metadata` — output contains project, branch, duration
4. `test_dissect_all_sessions` — when no session ID given, processes all sessions
5. `test_dissect_respects_since_filter` — since parameter filters sessions
6. `test_dissect_truncates_large_sessions` — sessions exceeding 50K chars get truncated reasoning

Function signature: `dissect_session(db_path: str, session_id: str) -> str` (returns the full prompt ready for LLM)
Function signature: `dissect_all(db_path: str, since: str | None, project: str | None) -> list[dict]` (returns list of {session_id, prompt})

Helper functions:
```python
def get_session_metadata(conn, session_id) -> dict:
    """Query sessions, session_files, session_refs for one session."""
    ...

def get_session_turns(conn, session_id) -> list[dict]:
    """Fetch ordered turns for a session."""
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

- [ ] **Step 3: Implement dissect.py**

Logic:
- Open DB, fetch turns for the session via `get_session_turns`
- Call `format_session_turns` on the raw turns
- Gather metadata via `get_session_metadata` (project, branch, duration, files, commits)
- Load prompt template from `prompts/dissect-session.md`
- Combine: template + metadata + formatted turns
- Return the complete prompt string

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Add `dissect` subcommand to cli.py**

**Backward compatibility:** Use subparsers but detect when no subcommand is given — fall back to existing `extract` behavior so that `python -m workflow_extractor.cli --json` still works.

The `dissect` subcommand supports:
- `--db` — path to session store (default: ~/.copilot/session-store.db)
- `--session` — specific session ID (optional; if omitted, process all)
- `--since` — date filter
- `--project` — project filter
- `--output-dir` — where to write prompt files (default: ./dissections/prompts/)
- `--dry-run` — print one prompt to stdout instead of writing files
- `--limit N` — max number of sessions to process

- [ ] **Step 6: Test CLI integration and backward compatibility**

Run new: `cd src && python -m workflow_extractor.cli dissect --db tests/fixtures/test_session_store.db --session s1 --dry-run`
Expected: formatted prompt printed to stdout

Run old: `cd src && python -m workflow_extractor.cli --db tests/fixtures/test_session_store.db --json --min-cluster 3`
Expected: existing JSON output (unchanged behavior)

- [ ] **Step 7: Commit**

```bash
git add src/workflow_extractor/dissect.py src/workflow_extractor/cli.py src/tests/test_dissect.py
git commit -m "feat: add dissect subcommand for session dissection"
```

---

### Task 4: Prompt Template File and Skill Trigger

The prompt template lives in `prompts/dissect-session.md` (single source of truth). The skill trigger lets users say "dissect my sessions" in a Copilot CLI conversation, which causes the agent to:
1. Run the Python CLI to generate prompt files
2. Read each prompt file
3. Produce the dissection markdown
4. Write it to `dissections/{session_id}.md`

**Files:**
- Create: `prompts/dissect-session.md` (the prompt template)
- Modify: `SKILL.md` (add dissect trigger)
- Modify: `src/workflow_extractor/dissect_prompt.py` (load from prompts/ file instead of hardcoding)

- [ ] **Step 1: Create the dissect prompt template file**

Write `prompts/dissect-session.md` — the canonical prompt that instructs the LLM to produce a dissection. Contains:
- Output structure (summary, category, skeleton, skill/agent flow)
- Category guidance (situational tags, not technical taxonomy)
- Skeleton instructions (free-form, concise, one line per turn, highlight notable moments naturally)
- Skill/agent flow instructions (describe transitions and relationships)

- [ ] **Step 2: Update dissect_prompt.py to load from file**

`build_dissect_prompt` should load `prompts/dissect-session.md` as the template rather than hardcoding instructions in Python. Fall back to a minimal embedded template if file not found.

- [ ] **Step 3: Update SKILL.md with dissect triggers**

Add triggers:
- "dissect my sessions"
- "dissect session <id>"
- "create session dissections"

Add usage documentation for the new workflow:
1. `python src/workflow_extractor/cli.py dissect --output-dir ./dissections/prompts/`
2. Agent reads prompts, produces dissections, writes to `./dissections/`

- [ ] **Step 4: Test end-to-end manually**

Run the skill trigger in a Copilot CLI session and verify it produces a dissection for a real session from the session store.

- [ ] **Step 5: Commit**

```bash
git add prompts/dissect-session.md SKILL.md src/workflow_extractor/dissect_prompt.py
git commit -m "feat: add dissect skill trigger and prompt template"
```

---

### Task 5: Output Writer

Writes the LLM-produced dissection to a markdown file in the dissections/ folder.

**Files:**
- Create: `src/workflow_extractor/write_dissection.py`
- Test: `src/tests/test_write_dissection.py`

- [ ] **Step 1: Write failing tests**

Tests:
1. `test_writes_markdown_file` — given dissection content and session_id, writes to `dissections/{session_id}.md`
2. `test_creates_output_dir` — creates dissections/ if it doesn't exist
3. `test_filename_from_session_id` — sanitizes session ID for filename
4. `test_skips_existing_unless_force` — won't overwrite unless `--force` flag

- [ ] **Step 2: Run tests to verify they fail**

- [ ] **Step 3: Implement write_dissection.py**

Simple: take the dissection markdown string, write it to `{output_dir}/{session_id}.md`.

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Commit**

```bash
git add src/workflow_extractor/write_dissection.py src/tests/test_write_dissection.py
git commit -m "feat: add dissection file writer"
```

---

### Task 6: Integration Test with Fixture DB

End-to-end test that runs the full dissect pipeline on the fixture DB (dry-run mode).

**Files:**
- Create: `src/tests/test_dissect_integration.py`

- [ ] **Step 1: Write integration test**

Test that:
1. Running `dissect_all` on fixture DB produces 5 prompts (one per session)
2. Each prompt contains the session's user messages
3. Each prompt contains metadata (project, branch)
4. Formatted turns preserve user message content
5. Tool call XML is converted to shorthand (not raw XML in output)

- [ ] **Step 2: Run and verify**

Run: `cd src && python -m pytest tests/test_dissect_integration.py -v`
Expected: All PASS

- [ ] **Step 3: Run full test suite**

Run: `cd src && python -m pytest tests/ -v`
Expected: All existing + new tests pass

- [ ] **Step 4: Commit**

```bash
git add src/tests/test_dissect_integration.py
git commit -m "test: add dissect integration tests"
```

---

## Summary

| Task | What it builds | Depends on |
|------|---------------|------------|
| 1 | Turn formatter (raw → LLM-ready) | — |
| 2 | Prompt template (Python helper) | — |
| 3 | Dissect subcommand + orchestration | 1, 2 |
| 4 | Prompt file + skill trigger | 2, 3 |
| 5 | Output file writer | — |
| 6 | Integration tests | 1, 2, 3, 5 |

Tasks 1, 2, and 5 are independent. Task 3 depends on 1+2. Task 4 depends on 2+3. Task 6 depends on all.

## Example Golden Output

For reference, here's what a completed dissection should look like:

```markdown
# Session: Fix tokenizer memory leak

**Category:** production debugging  
**Skills:** test-driven-development (turn 5)  
**Agents:** software-engineer (turn 6, delegated by TDD skill)  
**Flow:** investigation → user redirect → TDD → software-engineer

## Skeleton
1. user: describes memory leak in batch processing, pastes error log
2. agent: investigates tokenizer module — reads 3 files, runs memory profiler
3. user: redirects investigation — "it's the batch iterator, not the tokenizer"
4. agent: finds unbounded buffer growth in batch_iter.py
5. user: insists on red/green TDD before implementing fix
6. agent: writes failing test for buffer bounds, implements fix, confirms green
7. user: requests atomic commit with descriptive message
```
