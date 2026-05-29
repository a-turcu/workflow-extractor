# Workflow Extractor — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python tool that extracts recurring workflow patterns from the Copilot CLI session store and outputs one `.md` file per detected pattern.

**Architecture:** A 4-stage pipeline (extract → group → synthesize → output) implemented as a single Python package with a CLI entry point. The tool reads `~/.copilot/session-store.db` directly, runs heuristic grouping, then uses the LLM (via the invoking agent session) to name/describe patterns. Output is written to `./workflows/`.

**Tech Stack:** Python 3.10+, sqlite3 (stdlib), re (stdlib), argparse (stdlib). No external dependencies for extraction. LLM synthesis happens through the skill's own invocation context (the agent runs the tool, reads its structured output, then generates the .md files).

---

## File Structure

```
src/
├── workflow_extractor/
│   ├── __init__.py              # Package init
│   ├── __main__.py              # Module execution entry
│   ├── cli.py                   # CLI entry point (argparse)
│   ├── extract.py               # Step 1: SQL queries + regex → session fingerprints
│   ├── group.py                 # Step 2: Cluster sessions by skill/agent combo
│   └── patterns.py              # Regex patterns for skill/agent/tool detection
├── tests/
│   ├── __init__.py
│   ├── create_fixture.py        # Script to generate test database
│   ├── test_extract.py          # Tests for extraction logic
│   ├── test_group.py            # Tests for grouping logic
│   ├── test_patterns.py         # Tests for regex patterns
│   ├── test_cli.py              # Tests for CLI integration
│   ├── test_integration.py      # Tests against real session store
│   └── fixtures/
│       └── test_session_store.db  # Small test database with known data
├── SKILL.md                     # Skill definition for Copilot CLI
└── prompts/
    └── synthesize.md            # LLM prompt template for Step 3
```

**Design notes:**
- Steps 1-2 are pure Python (testable, deterministic)
- Step 3 (LLM synthesis) is a prompt template — the invoking agent handles the actual LLM call
- Step 4 (output) is handled by the agent writing .md files from LLM output
- The CLI outputs structured JSON that the skill/agent consumes

---

## Task 1: Project Scaffolding

**Files:**
- Create: `src/workflow_extractor/__init__.py`
- Create: `src/workflow_extractor/cli.py`
- Create: `src/tests/__init__.py`
- Create: `SKILL.md`

- [ ] **Step 1: Create project directory structure**

```bash
mkdir -p src/workflow_extractor src/tests/fixtures prompts
```

- [ ] **Step 2: Create package init**

```python
# src/workflow_extractor/__init__.py
"""Workflow Extractor — extracts recurring AI workflow patterns from session history."""

__version__ = "0.1.0"
```

- [ ] **Step 3: Create minimal CLI entry point**

```python
# src/workflow_extractor/cli.py
"""CLI entry point for workflow extraction."""
import argparse
import json
import sys


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extract recurring workflow patterns from Copilot CLI session store"
    )
    parser.add_argument(
        "--db",
        default="~/.copilot/session-store.db",
        help="Path to session store database",
    )
    parser.add_argument(
        "--output-dir",
        default="./workflows",
        help="Directory to write workflow .md files",
    )
    parser.add_argument(
        "--min-cluster",
        type=int,
        default=3,
        help="Minimum sessions to form a workflow pattern",
    )
    parser.add_argument(
        "--since",
        help="Only analyze sessions from this date (ISO format)",
    )
    parser.add_argument(
        "--project",
        help="Filter to sessions in this project directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON instead of markdown files",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    # Pipeline will be wired here
    print(json.dumps({"status": "not_implemented"}))
    sys.exit(0)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Create test init**

```python
# src/tests/__init__.py
```

- [ ] **Step 5: Create SKILL.md**

```markdown
---
name: workflow-extractor
version: 0.1.0
description: |
  Extracts recurring workflow patterns from your Copilot CLI session history.
  Detects which skills, agents, and tool combinations you use repeatedly,
  then generates one shareable .md file per workflow pattern. Use when asked
  to "extract my workflows", "generate workflow cards", or "what patterns do I use".
triggers:
  - extract my workflows
  - generate my workflow cards
  - what patterns do I use
  - show my workflow patterns
---

# Workflow Extractor

Analyzes your session history to find recurring workflow patterns.

## Usage

Run the extraction pipeline:

\```bash
python src/workflow_extractor/cli.py --db ~/.copilot/session-store.db --json
\```

The tool outputs structured JSON describing detected workflow clusters.
Then use the LLM to synthesize each cluster into a named workflow card.

## Pipeline

1. **Extract** — Read session store, fingerprint each session (skills, agents, tools, turns, files, commits)
2. **Group** — Cluster sessions by (skills_used, agents_used) combination, minimum 3 per cluster
3. **Synthesize** — (LLM step) Name and describe each workflow pattern from user messages
4. **Output** — Write one .md file per workflow to ./workflows/

## Output Format

Each workflow file contains:
- When to use (task type / context)
- Step sequence (user actions + skill/agent involvement)
- Skills & agents used
- Usage stats (session count, projects, avg turns, commits)
```

- [ ] **Step 6: Commit**

```bash
git add src/ SKILL.md prompts/
git commit -m "feat: scaffold workflow extractor project"
```

---

## Task 2: Regex Pattern Definitions

**Files:**
- Create: `src/workflow_extractor/patterns.py`
- Create: `src/tests/test_patterns.py`

- [ ] **Step 1: Write failing tests for pattern detection**

```python
# src/tests/test_patterns.py
"""Tests for skill/agent/tool pattern detection."""
from workflow_extractor.patterns import detect_skills, detect_agents, detect_tools


def test_detect_brainstorming_skill():
    text = '''<skill-context name="brainstorming">some content</skill-context>'''
    assert "brainstorming" in detect_skills(text)


def test_detect_writing_plans_skill():
    text = '''<skill-context name="writing-plans">content</skill-context>'''
    assert "writing-plans" in detect_skills(text)


def test_detect_no_skills():
    text = "Just a normal response with no skill invocations."
    assert detect_skills(text) == []


def test_detect_software_engineer_agent():
    text = '''"agent_type": "software-engineer"'''
    assert "software-engineer" in detect_agents(text)


def test_detect_explore_agent():
    text = '''"agent_type": "explore"'''
    assert "explore" in detect_agents(text)


def test_detect_no_agents():
    text = "No agents delegated here."
    assert detect_agents(text) == []


def test_detect_edit_tool():
    text = '''<invoke name="edit">'''
    assert "edit" in detect_tools(text)


def test_detect_multiple_tools():
    text = '''<invoke name="edit"><invoke name="bash"><invoke name="grep">'''
    tools = detect_tools(text)
    assert "edit" in tools
    assert "bash" in tools
    assert "grep" in tools


def test_detect_tool_counts():
    text = '''<invoke name="edit"><invoke name="edit"><invoke name="bash">'''
    from workflow_extractor.patterns import count_tools
    counts = count_tools(text)
    assert counts["edit"] == 2
    assert counts["bash"] == 1
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_patterns.py -v
```

Expected: ImportError / ModuleNotFoundError

- [ ] **Step 3: Implement patterns module**

```python
# src/workflow_extractor/patterns.py
"""Regex patterns for detecting skills, agents, and tools in session text."""
import re
from collections import Counter


SKILL_PATTERN = re.compile(r'skill-context name="([^"]+)"')

AGENT_PATTERN = re.compile(r'"agent_type":\s*"([^"]+)"')

TOOL_PATTERN = re.compile(r'invoke name="([^"]+)"')

KNOWN_SKILLS = {
    "brainstorming",
    "writing-plans",
    "systematic-debugging",
    "test-driven-development",
    "using-superpowers",
    "executing-plans",
    "verification-before-completion",
    "dispatching-parallel-agents",
    "subagent-driven-development",
    "receiving-code-review",
    "requesting-code-review",
    "using-git-worktrees",
    "finishing-a-development-branch",
    "writing-skills",
}

KNOWN_AGENTS = {
    "software-engineer",
    "data-engineer",
    "data-scientist",
    "documentation-writer",
    "software-architect",
    "testing-engineer",
    "ui-ux-expert",
    "explore",
    "task",
    "general-purpose",
    "rubber-duck",
    "code-review",
    "research",
    "security-review",
}

KNOWN_TOOLS = {
    "edit",
    "create",
    "bash",
    "grep",
    "glob",
    "view",
    "task",
    "sql",
    "ask_user",
    "web_fetch",
}


def detect_skills(text: str) -> list[str]:
    """Find all skill invocations in text."""
    matches = SKILL_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_SKILLS))


def detect_agents(text: str) -> list[str]:
    """Find all agent delegations in text."""
    matches = AGENT_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_AGENTS))


def detect_tools(text: str) -> list[str]:
    """Find all unique tool invocations in text."""
    matches = TOOL_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_TOOLS))


def count_tools(text: str) -> dict[str, int]:
    """Count tool invocations by type."""
    matches = TOOL_PATTERN.findall(text)
    counts = Counter(m for m in matches if m in KNOWN_TOOLS)
    return dict(counts)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_patterns.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/workflow_extractor/patterns.py src/tests/test_patterns.py
git commit -m "feat: add regex pattern detection for skills, agents, tools"
```

---

## Task 3: Session Extraction (SQL + Pattern Detection)

**Files:**
- Create: `src/workflow_extractor/extract.py`
- Create: `src/tests/test_extract.py`
- Create: `src/tests/create_fixture.py`
- Create: `src/tests/fixtures/test_session_store.db` (generated)

- [ ] **Step 1: Create test fixture database**

```python
# src/tests/create_fixture.py
"""Create a small test session store for unit tests."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")


def create_fixture():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""CREATE TABLE sessions (
        id TEXT PRIMARY KEY, cwd TEXT, repository TEXT, host_type TEXT,
        branch TEXT, summary TEXT,
        created_at TEXT DEFAULT (datetime('now')),
        updated_at TEXT DEFAULT (datetime('now'))
    )""")

    c.execute("""CREATE TABLE turns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        turn_index INTEGER NOT NULL,
        user_message TEXT, assistant_response TEXT,
        timestamp TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, turn_index)
    )""")

    c.execute("""CREATE TABLE session_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        file_path TEXT NOT NULL, tool_name TEXT, turn_index INTEGER,
        first_seen_at TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, file_path)
    )""")

    c.execute("""CREATE TABLE session_refs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        ref_type TEXT NOT NULL, ref_value TEXT NOT NULL, turn_index INTEGER,
        created_at TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, ref_type, ref_value)
    )""")

    # Session 1: brainstorming + software-engineer (feature dev)
    c.execute("INSERT INTO sessions VALUES ('s1', '/home/user/project-a', NULL, NULL, 'feature/auth', 'Build auth module', '2026-05-01T08:00:00Z', '2026-05-01T08:45:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 0, 'I want to build a JWT auth module with login, logout, refresh', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-01T08:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 1, 'yes go ahead with approach 2', '\"agent_type\": \"software-engineer\"', '2026-05-01T08:10:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 2, 'also add rate limiting', 'Done. <invoke name=\"edit\">', '2026-05-01T08:30:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's1', 'src/auth.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_files VALUES (NULL, 's1', 'src/middleware.py', 'edit', 1, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's1', 'commit', 'abc123', 2, NULL)")

    # Session 2: brainstorming + software-engineer (different feature)
    c.execute("INSERT INTO sessions VALUES ('s2', '/home/user/project-a', NULL, NULL, 'feature/dashboard', 'Build dashboard', '2026-05-03T09:00:00Z', '2026-05-03T09:50:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 0, 'Build a metrics dashboard showing user activity over time', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-03T09:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 1, 'use chart.js not d3', '\"agent_type\": \"software-engineer\"', '2026-05-03T09:15:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 2, 'commit this', '<invoke name=\"edit\"><invoke name=\"create\">', '2026-05-03T09:40:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's2', 'src/dashboard.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_files VALUES (NULL, 's2', 'src/charts.js', 'create', 1, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's2', 'commit', 'def456', 2, NULL)")

    # Session 3: brainstorming + software-engineer (third instance)
    c.execute("INSERT INTO sessions VALUES ('s3', '/home/user/project-b', NULL, NULL, 'feature/api', 'Build REST API', '2026-05-05T10:00:00Z', '2026-05-05T10:30:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's3', 0, 'Create a REST API for managing user preferences with CRUD endpoints', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-05T10:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's3', 1, 'no, use FastAPI not Flask', '\"agent_type\": \"software-engineer\" <invoke name=\"edit\">', '2026-05-05T10:15:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's3', 'src/api.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's3', 'commit', 'ghi789', 1, NULL)")

    # Session 4: no skills, no agents (direct coding)
    c.execute("INSERT INTO sessions VALUES ('s4', '/home/user/project-a', NULL, NULL, 'main', 'Fix typo', '2026-05-06T14:00:00Z', '2026-05-06T14:05:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's4', 0, 'fix the typo in readme line 3', '<invoke name=\"edit\">', '2026-05-06T14:00:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's4', 'README.md', 'edit', 0, NULL)")

    # Session 5: explore agent only (research)
    c.execute("INSERT INTO sessions VALUES ('s5', '/home/user/project-a', NULL, NULL, 'main', 'Research options', '2026-05-07T11:00:00Z', '2026-05-07T11:20:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's5', 0, 'what database should I use for time series data', '\"agent_type\": \"explore\" lots of research...', '2026-05-07T11:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's5', 1, 'compare influxdb vs timescaledb', 'more exploration \"agent_type\": \"explore\"', '2026-05-07T11:10:00Z')")

    conn.commit()
    conn.close()
    print(f"Created fixture at {DB_PATH}")


if __name__ == "__main__":
    create_fixture()
```

- [ ] **Step 2: Run fixture creation**

```bash
cd /gpfs/home6/aturcu/skill && python src/tests/create_fixture.py
```

- [ ] **Step 3: Write failing tests for extraction**

```python
# src/tests/test_extract.py
"""Tests for session extraction."""
import os
from workflow_extractor.extract import extract_sessions

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")


def test_extract_returns_all_sessions():
    sessions = extract_sessions(FIXTURE_DB)
    assert len(sessions) == 5


def test_extract_session_has_required_fields():
    sessions = extract_sessions(FIXTURE_DB)
    s = sessions[0]
    assert "session_id" in s
    assert "created_at" in s
    assert "duration_minutes" in s
    assert "project" in s
    assert "branch" in s
    assert "turn_count" in s
    assert "user_messages" in s
    assert "files_edited" in s
    assert "files_created" in s
    assert "commits" in s
    assert "skills_used" in s
    assert "agents_used" in s
    assert "dominant_tools" in s


def test_extract_detects_skills_in_session():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert "brainstorming" in s1["skills_used"]


def test_extract_detects_agents_in_session():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert "software-engineer" in s1["agents_used"]


def test_extract_collects_all_user_messages():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert len(s1["user_messages"]) == 3
    assert "JWT auth" in s1["user_messages"][0]
    assert "rate limiting" in s1["user_messages"][2]


def test_extract_counts_files():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["files_created"] == 1
    assert s1["files_edited"] == 1


def test_extract_counts_commits():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["commits"] == 1


def test_extract_calculates_duration():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["duration_minutes"] == 45


def test_extract_with_since_filter():
    sessions = extract_sessions(FIXTURE_DB, since="2026-05-05")
    assert all(s["created_at"] >= "2026-05-05" for s in sessions)


def test_extract_with_project_filter():
    sessions = extract_sessions(FIXTURE_DB, project="project-a")
    assert all("project-a" in s["project"] for s in sessions)


def test_extract_no_skills_session():
    sessions = extract_sessions(FIXTURE_DB)
    s4 = next(s for s in sessions if s["session_id"] == "s4")
    assert s4["skills_used"] == []
    assert s4["agents_used"] == []
```

- [ ] **Step 4: Run tests to verify they fail**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_extract.py -v
```

Expected: ImportError

- [ ] **Step 5: Implement extract module**

```python
# src/workflow_extractor/extract.py
"""Step 1: Extract session fingerprints from the session store."""
import sqlite3
import os
from datetime import datetime

from .patterns import detect_skills, detect_agents, detect_tools, count_tools


def extract_sessions(
    db_path: str,
    since: str | None = None,
    project: str | None = None,
) -> list[dict]:
    """Extract fingerprints for all sessions in the store.

    Args:
        db_path: Path to session-store.db
        since: Optional ISO date string to filter sessions from
        project: Optional project directory name to filter by

    Returns:
        List of session fingerprint dicts
    """
    db_path = os.path.expanduser(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = "SELECT id, cwd, branch, summary, created_at, updated_at FROM sessions WHERE 1=1"
    params = []

    if since:
        query += " AND created_at >= ?"
        params.append(since)
    if project:
        query += " AND cwd LIKE ?"
        params.append(f"%{project}%")

    query += " ORDER BY created_at"

    sessions = conn.execute(query, params).fetchall()
    results = []

    for session in sessions:
        sid = session["id"]

        turns = conn.execute(
            "SELECT turn_index, user_message, assistant_response FROM turns WHERE session_id = ? ORDER BY turn_index",
            (sid,),
        ).fetchall()

        files = conn.execute(
            "SELECT file_path, tool_name FROM session_files WHERE session_id = ?",
            (sid,),
        ).fetchall()

        refs = conn.execute(
            "SELECT ref_type, ref_value FROM session_refs WHERE session_id = ?",
            (sid,),
        ).fetchall()

        # Aggregate text for pattern detection
        all_assistant_text = " ".join(t["assistant_response"] or "" for t in turns)
        all_text = all_assistant_text + " ".join(t["user_message"] or "" for t in turns)

        # Detect patterns
        skills = detect_skills(all_text)
        agents = detect_agents(all_assistant_text)
        tools = count_tools(all_assistant_text)

        # Top 3 tools
        sorted_tools = sorted(tools.items(), key=lambda x: x[1], reverse=True)
        dominant_tools = [t[0] for t in sorted_tools[:3]]

        # Duration
        duration = _calc_duration(session["created_at"], session["updated_at"])

        # Project name
        project_name = _extract_project(session["cwd"])

        # User messages (full text, skip skill-context injections)
        user_messages = [
            t["user_message"]
            for t in turns
            if t["user_message"] and not t["user_message"].startswith("<skill-context")
        ]

        # File counts
        files_created = sum(1 for f in files if f["tool_name"] == "create")
        files_edited = sum(1 for f in files if f["tool_name"] == "edit")

        # Commits
        commits = sum(1 for r in refs if r["ref_type"] == "commit")

        # Extensions
        extensions = sorted(set(
            os.path.splitext(f["file_path"])[1]
            for f in files
            if os.path.splitext(f["file_path"])[1]
        ))

        results.append({
            "session_id": sid,
            "created_at": session["created_at"],
            "duration_minutes": duration,
            "project": project_name,
            "branch": session["branch"],
            "turn_count": len(turns),
            "user_messages": user_messages,
            "files_edited": files_edited,
            "files_created": files_created,
            "file_extensions": extensions,
            "commits": commits,
            "skills_used": skills,
            "agents_used": agents,
            "dominant_tools": dominant_tools,
        })

    conn.close()
    return results


def _calc_duration(created_at: str | None, updated_at: str | None) -> int:
    """Calculate session duration in minutes from timestamps."""
    if not created_at or not updated_at:
        return 0
    try:
        created = created_at.replace("Z", "").split(".")[0]
        updated = updated_at.replace("Z", "").split(".")[0]
        start = datetime.strptime(created, "%Y-%m-%dT%H:%M:%S")
        end = datetime.strptime(updated, "%Y-%m-%dT%H:%M:%S")
        return max(0, int((end - start).total_seconds() / 60))
    except (ValueError, TypeError):
        return 0


def _extract_project(cwd: str | None) -> str:
    """Extract project name from working directory path."""
    if not cwd:
        return "unknown"
    parts = cwd.rstrip("/").split("/")
    clean = [p for p in parts if p != ".worktrees"]
    return clean[-1] if clean else "unknown"
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_extract.py -v
```

Expected: All PASS

- [ ] **Step 7: Commit**

```bash
git add src/workflow_extractor/extract.py src/tests/test_extract.py src/tests/create_fixture.py
git commit -m "feat: implement session extraction from store"
```

---

## Task 4: Session Grouping

**Files:**
- Create: `src/workflow_extractor/group.py`
- Create: `src/tests/test_group.py`

- [ ] **Step 1: Write failing tests for grouping**

```python
# src/tests/test_group.py
"""Tests for session grouping logic."""
from workflow_extractor.group import group_sessions


def _make_session(sid, skills, agents):
    return {
        "session_id": sid,
        "created_at": "2026-05-01T08:00:00Z",
        "duration_minutes": 30,
        "project": "test-project",
        "branch": "main",
        "turn_count": 5,
        "user_messages": ["test message"],
        "files_edited": 1,
        "files_created": 0,
        "file_extensions": [".py"],
        "commits": 1,
        "skills_used": skills,
        "agents_used": agents,
        "dominant_tools": ["edit"],
    }


def test_group_clusters_by_skill_agent_combo():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
        _make_session("s4", [], []),
        _make_session("s5", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 1
    assert groups[0]["key"] == (("brainstorming",), ("software-engineer",))
    assert len(groups[0]["sessions"]) == 3


def test_group_respects_min_cluster():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", [], ["explore"]),
        _make_session("s4", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 0


def test_group_multiple_clusters():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
        _make_session("s4", [], ["explore"]),
        _make_session("s5", [], ["explore"]),
        _make_session("s6", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 2


def test_group_includes_aggregate_stats():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
    ]
    sessions[0]["duration_minutes"] = 30
    sessions[1]["duration_minutes"] = 60
    sessions[2]["duration_minutes"] = 45
    groups = group_sessions(sessions, min_cluster=3)
    assert groups[0]["aggregate"]["avg_duration"] == 45
    assert groups[0]["aggregate"]["session_count"] == 3


def test_group_empty_input():
    groups = group_sessions([], min_cluster=3)
    assert groups == []
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_group.py -v
```

Expected: ImportError

- [ ] **Step 3: Implement grouping module**

```python
# src/workflow_extractor/group.py
"""Step 2: Group sessions into workflow clusters by skill/agent combination."""
from collections import defaultdict


def group_sessions(sessions: list[dict], min_cluster: int = 3) -> list[dict]:
    """Cluster sessions by (skills_used, agents_used) tuple.

    Args:
        sessions: List of session fingerprints from extract step
        min_cluster: Minimum sessions required to form a cluster

    Returns:
        List of cluster dicts, each with key, sessions, and aggregate stats
    """
    if not sessions:
        return []

    clusters = defaultdict(list)
    for session in sessions:
        key = (tuple(sorted(session["skills_used"])), tuple(sorted(session["agents_used"])))
        clusters[key].append(session)

    results = []
    for key, cluster_sessions in clusters.items():
        if len(cluster_sessions) < min_cluster:
            continue

        results.append({
            "key": key,
            "sessions": cluster_sessions,
            "aggregate": _compute_aggregate(cluster_sessions),
        })

    results.sort(key=lambda x: x["aggregate"]["session_count"], reverse=True)
    return results


def _compute_aggregate(sessions: list[dict]) -> dict:
    """Compute aggregate statistics for a cluster."""
    n = len(sessions)

    durations = [s["duration_minutes"] for s in sessions]
    turn_counts = [s["turn_count"] for s in sessions]
    files_touched = [s["files_edited"] + s["files_created"] for s in sessions]
    commits = [s["commits"] for s in sessions]

    projects = sorted(set(s["project"] for s in sessions))

    dates = sorted(s["created_at"] for s in sessions if s["created_at"])
    date_range = (dates[0][:10], dates[-1][:10]) if dates else ("unknown", "unknown")

    sessions_with_commits = sum(1 for c in commits if c > 0)

    return {
        "session_count": n,
        "avg_duration": round(sum(durations) / n) if n else 0,
        "avg_turns": round(sum(turn_counts) / n, 1) if n else 0,
        "avg_files_touched": round(sum(files_touched) / n, 1) if n else 0,
        "total_commits": sum(commits),
        "sessions_with_commits": sessions_with_commits,
        "projects": projects,
        "date_range": date_range,
    }
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_group.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/workflow_extractor/group.py src/tests/test_group.py
git commit -m "feat: implement session grouping by skill/agent combination"
```

---

## Task 5: LLM Prompt Template

**Files:**
- Create: `prompts/synthesize.md`

- [ ] **Step 1: Write the synthesis prompt template**

````markdown
# Workflow Pattern Synthesis

You are analyzing a developer's recurring workflow patterns with AI coding agents.

Below is a cluster of {session_count} sessions that share a similar skill/agent usage pattern:
- **Skills used:** {skills}
- **Agents used:** {agents}

For each session, you have all the user's messages — they show how the developer interacts: specifications, corrections, explorations, pivots.

## Sessions

{sessions_block}

## Aggregate Stats

- Average duration: {avg_duration} min
- Average turns: {avg_turns}
- Projects: {projects}
- Commits produced: {sessions_with_commits} of {session_count} sessions

## Your Task

Analyze these sessions and produce:

1. **Workflow name** (3-5 words, descriptive of what this workflow accomplishes)
2. **When to use** (1-2 sentences: what type of task or context triggers this workflow)
3. **Workflow steps** (numbered list, each step states: who does it (user/skill/agent), what they do, and any notable interaction patterns like corrections or explorations that recur)
4. **Interaction style notes** (optional: if you notice a consistent way the user communicates — e.g., always provides specs upfront, frequently corrects direction, explores before committing — note it in 1-2 sentences)

Output in this exact markdown format:

```
# {Workflow Name}

## When to use
{description}

## Workflow steps
1. **{Step}** — {description}
2. ...

## Skills & agents used
- Skills: `skill-a`, `skill-b`
- Agents: `agent-x`, `agent-y`
- Key tools: {dominant tools from sessions}

## Usage stats
- Sessions: {N} ({date_range})
- Projects: {projects}
- Avg turns: {X} | Avg duration: {Y} min
- Files touched: avg {Z} per session
- Commits produced: {N} of {M} sessions

## Interaction style
{notes or "N/A"}
```
````

- [ ] **Step 2: Commit**

```bash
git add prompts/synthesize.md
git commit -m "feat: add LLM synthesis prompt template"
```

---

## Task 6: Wire the CLI Pipeline

**Files:**
- Modify: `src/workflow_extractor/cli.py`
- Create: `src/workflow_extractor/__main__.py`
- Create: `src/tests/test_cli.py`

- [ ] **Step 1: Write failing test for CLI JSON output**

```python
# src/tests/test_cli.py
"""Tests for CLI pipeline integration."""
import json
import os
import subprocess
import sys

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")


def test_cli_json_output():
    result = subprocess.run(
        [sys.executable, "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "3"],
        capture_output=True,
        text=True,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert "clusters" in data
    assert len(data["clusters"]) >= 1


def test_cli_json_cluster_structure():
    result = subprocess.run(
        [sys.executable, "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "3"],
        capture_output=True,
        text=True,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
    )
    data = json.loads(result.stdout)
    cluster = data["clusters"][0]
    assert "skills" in cluster
    assert "agents" in cluster
    assert "session_count" in cluster
    assert "user_messages" in cluster
    assert "aggregate" in cluster


def test_cli_min_cluster_filter():
    result = subprocess.run(
        [sys.executable, "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "10"],
        capture_output=True,
        text=True,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
    )
    data = json.loads(result.stdout)
    assert data["clusters"] == []
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /gpfs/home6/aturcu/skill && python -m pytest src/tests/test_cli.py -v
```

Expected: FAIL (CLI returns `{"status": "not_implemented"}`)

- [ ] **Step 3: Implement full CLI pipeline**

```python
# src/workflow_extractor/cli.py
"""CLI entry point for workflow extraction."""
import argparse
import json
import sys

from .extract import extract_sessions
from .group import group_sessions


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Extract recurring workflow patterns from Copilot CLI session store"
    )
    parser.add_argument(
        "--db",
        default="~/.copilot/session-store.db",
        help="Path to session store database",
    )
    parser.add_argument(
        "--output-dir",
        default="./workflows",
        help="Directory to write workflow .md files",
    )
    parser.add_argument(
        "--min-cluster",
        type=int,
        default=3,
        help="Minimum sessions to form a workflow pattern",
    )
    parser.add_argument(
        "--since",
        help="Only analyze sessions from this date (ISO format)",
    )
    parser.add_argument(
        "--project",
        help="Filter to sessions in this project directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON (for LLM consumption)",
    )
    return parser.parse_args(argv)


def run_pipeline(args) -> dict:
    """Run the extraction and grouping pipeline."""
    # Step 1: Extract
    sessions = extract_sessions(
        db_path=args.db,
        since=args.since,
        project=args.project,
    )

    # Step 2: Group
    clusters = group_sessions(sessions, min_cluster=args.min_cluster)

    # Step 3: Format for output
    output_clusters = []
    for cluster in clusters:
        skills = list(cluster["key"][0])
        agents = list(cluster["key"][1])

        # Collect all user messages across sessions in this cluster
        all_user_messages = {}
        for s in cluster["sessions"]:
            all_user_messages[s["session_id"]] = {
                "project": s["project"],
                "branch": s["branch"],
                "duration_minutes": s["duration_minutes"],
                "turn_count": s["turn_count"],
                "messages": s["user_messages"],
            }

        output_clusters.append({
            "skills": skills,
            "agents": agents,
            "session_count": cluster["aggregate"]["session_count"],
            "aggregate": cluster["aggregate"],
            "user_messages": all_user_messages,
        })

    return {"clusters": output_clusters, "total_sessions_analyzed": len(sessions)}


def main(argv=None):
    args = parse_args(argv)
    result = run_pipeline(args)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(f"Analyzed {result['total_sessions_analyzed']} sessions")
        print(f"Found {len(result['clusters'])} workflow patterns")
        for i, cluster in enumerate(result["clusters"], 1):
            skills = ", ".join(cluster["skills"]) or "(none)"
            agents = ", ".join(cluster["agents"]) or "(none)"
            print(f"  {i}. Skills: [{skills}] + Agents: [{agents}] ({cluster['session_count']} sessions)")

    sys.exit(0)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Add `__main__.py` for module execution**

```python
# src/workflow_extractor/__main__.py
"""Allow running as python -m workflow_extractor."""
from .cli import main

main()
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
cd /gpfs/home6/aturcu/skill/src && python -m pytest tests/test_cli.py -v
```

Expected: All PASS

- [ ] **Step 6: Run against real session store to verify**

```bash
cd /gpfs/home6/aturcu/skill/src && python -m workflow_extractor.cli --db ~/.copilot/session-store.db --json | python -m json.tool | head -50
```

Expected: JSON output with detected clusters from real data

- [ ] **Step 7: Commit**

```bash
git add src/workflow_extractor/cli.py src/workflow_extractor/__main__.py src/tests/test_cli.py
git commit -m "feat: wire full extraction pipeline in CLI"
```

---

## Task 7: Integration Test with Real Data

**Files:**
- Create: `src/tests/test_integration.py`

- [ ] **Step 1: Write integration test**

```python
# src/tests/test_integration.py
"""Integration test against the real session store (skipped if not available)."""
import os
import pytest

from workflow_extractor.cli import run_pipeline

REAL_DB = os.path.expanduser("~/.copilot/session-store.db")


@pytest.mark.skipif(
    not os.path.exists(REAL_DB),
    reason="Real session store not available",
)
class TestRealSessionStore:
    def test_extraction_completes(self):
        class Args:
            db = REAL_DB
            since = None
            project = None
            min_cluster = 3

        result = run_pipeline(Args())
        assert result["total_sessions_analyzed"] > 0

    def test_clusters_found(self):
        class Args:
            db = REAL_DB
            since = None
            project = None
            min_cluster = 3

        result = run_pipeline(Args())
        assert len(result["clusters"]) >= 1

    def test_cluster_has_user_messages(self):
        class Args:
            db = REAL_DB
            since = None
            project = None
            min_cluster = 3

        result = run_pipeline(Args())
        if result["clusters"]:
            cluster = result["clusters"][0]
            assert len(cluster["user_messages"]) >= 3
            first_session = list(cluster["user_messages"].values())[0]
            assert len(first_session["messages"]) >= 1
```

- [ ] **Step 2: Run integration test**

```bash
cd /gpfs/home6/aturcu/skill/src && python -m pytest tests/test_integration.py -v
```

Expected: All PASS

- [ ] **Step 3: Commit**

```bash
git add src/tests/test_integration.py
git commit -m "test: add integration test against real session store"
```

---

## Task 8: End-to-End Run & Generate Workflow Files

This task uses the CLI + the LLM (this agent) to produce actual workflow .md files.

- [ ] **Step 1: Run extraction against real store**

```bash
cd /gpfs/home6/aturcu/skill/src && python -m workflow_extractor.cli --db ~/.copilot/session-store.db --json > /tmp/workflow-clusters.json
```

- [ ] **Step 2: Review clusters and generate .md files**

Read the JSON output. For each cluster, use the LLM prompt template from `prompts/synthesize.md` to generate a workflow card. Write each to `workflows/{slug}.md`.

- [ ] **Step 3: Create workflows directory and write files**

```bash
mkdir -p /gpfs/home6/aturcu/skill/workflows
```

For each detected pattern, create a `.md` file following the output template from the design spec.

- [ ] **Step 4: Review generated files and commit**

```bash
git add workflows/
git commit -m "feat: generate initial workflow cards from session data"
```

---

## Summary

| Task | What it produces | Tests |
|---|---|---|
| 1. Scaffolding | Project structure + SKILL.md | — |
| 2. Patterns | Regex detection for skills/agents/tools | 11 unit tests |
| 3. Extraction | Per-session fingerprints from SQLite | 10 unit tests |
| 4. Grouping | Session clusters by skill/agent combo | 5 unit tests |
| 5. Prompt | LLM synthesis template | — |
| 6. CLI | Wired pipeline with JSON output | 3 integration tests |
| 7. Integration | Verification against real data | 3 integration tests |
| 8. End-to-End | Actual .md workflow files | Manual review |
