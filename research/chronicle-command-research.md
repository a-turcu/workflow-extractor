# Research: GitHub Copilot CLI `/chronicle` Command

**Date:** 2026-06-02  
**Sources:**
- https://docs.github.com/en/copilot/concepts/agents/copilot-cli/chronicle
- https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/chronicle
- https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference
- Local binary inspection (`~/.local/bin/copilot`)
- Local session store schema (`~/.copilot/session-store.db`)

---

## Overview

`/chronicle` is a built-in slash command (experimental, requires `/experimental on`) that uses the local session store to provide insights about CLI usage. It has four subcommands:

| Subcommand | Description |
|---|---|
| `standup` | Summarizes recent work by branch/PR/status |
| `tips` | Personalized usage coaching based on patterns |
| `improve` | Suggests custom instruction improvements from friction signals |
| `reindex` | Rebuilds the session store from session files |

---

## Architecture

### Data Source

`/chronicle` queries `~/.copilot/session-store.db` (SQLite). The schema:

```sql
-- Sessions metadata
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    cwd TEXT,
    repository TEXT,
    host_type TEXT,
    branch TEXT,
    summary TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

-- Conversation turns
CREATE TABLE turns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    turn_index INTEGER NOT NULL,
    user_message TEXT,
    assistant_response TEXT,
    timestamp TEXT DEFAULT (datetime('now')),
    UNIQUE(session_id, turn_index)
);

-- Checkpoints (session summaries at milestones)
CREATE TABLE checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    checkpoint_number INTEGER NOT NULL,
    title TEXT,
    overview TEXT,
    history TEXT,
    work_done TEXT,
    technical_details TEXT,
    important_files TEXT,
    next_steps TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    UNIQUE(session_id, checkpoint_number)
);

-- Files touched during sessions
CREATE TABLE session_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    file_path TEXT NOT NULL,
    tool_name TEXT,
    turn_index INTEGER,
    first_seen_at TEXT DEFAULT (datetime('now')),
    UNIQUE(session_id, file_path)
);

-- References to commits, PRs, issues
CREATE TABLE session_refs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    ref_type TEXT NOT NULL,
    ref_value TEXT NOT NULL,
    turn_index INTEGER,
    created_at TEXT DEFAULT (datetime('now')),
    UNIQUE(session_id, ref_type, ref_value)
);

-- Tool calls, shell commands, outputs
CREATE TABLE forge_trajectory_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    tool_call_id TEXT,
    turn_index INTEGER,
    event_type TEXT NOT NULL,
    command TEXT,
    output TEXT,
    exit_code INTEGER,
    event_key TEXT,
    event_value TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Full-text search index
CREATE VIRTUAL TABLE search_index USING fts5(
    content,
    session_id UNINDEXED,
    source_type UNINDEXED,
    source_id UNINDEXED
);

-- Dynamic context items (learned patterns)
CREATE TABLE dynamic_context_items (
    repository TEXT NOT NULL,
    branch TEXT NOT NULL,
    src TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    read_count INTEGER NOT NULL DEFAULT 0,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (repository, branch, src, name)
);
```

### How It Works

`/chronicle` is a **built-in slash command** (not a skill). The prompts are compiled into the Go binary and cannot be extracted. The flow is:

1. User types `/chronicle <subcommand>`
2. CLI pre-fetches relevant session data from SQLite
3. Data is injected as context into a prompt template
4. LLM synthesizes the response (the AI does the analysis)

---

## Subcommand Details

### `/chronicle standup`

**Purpose:** Generate a daily standup report from recent sessions.

**Behavior:**
- Default time window: last 24 hours (configurable: "last 3 days", etc.)
- Groups work by branch and repository
- Labels items by completion status (✅ Done, 🚧 In Progress)
- Includes branch names, session IDs, PR links
- Checks current status of linked PRs

**Example output:**
```
Standup for March 13 2026:

✅ Done

myapp-repo repo maintenance (main branch)
 - Synced local, cleaned files, audited deps, reviewed architecture
 - Session: 69a027e4-9b7b-493e-922e-107acd25abab

🚧 In Progress

MyApp configuration (suppress-start-message branch, myapp-repo)
 - Suppressing startup init prompt message
 - Session: 3034d813-3e1f-413a-b3d9-15427ef8c19c
```

**Data queries likely used:**
- `sessions` filtered by `created_at`/`updated_at` within time window
- `session_refs` where `ref_type = 'pr'` for PR status
- `checkpoints` for work summaries
- Branch names from `sessions.branch`

---

### `/chronicle tips`

**Purpose:** Personalized CLI usage coaching.

**Behavior:**
- Analyzes recent sessions to understand how the user works
- Examines actual prompts, tools used, features NOT tried
- Cross-references with full set of available CLI features (skills, agents, MCP servers)
- Provides 3-5 personalized recommendations
- Can be focused: `/chronicle tips for better prompting`

**Example output:**
```
1. Use @ to mention files instead of pasting content
2. Iterate within a session — don't start over
3. Try /research for your exploration work
4. Turn recurring prompts into a custom agent
5. Use plan mode for multi-step work
```

**Data queries likely used:**
- `turns.user_message` to analyze prompting patterns
- `forge_trajectory_events` to see which tools are used
- Feature catalog (hardcoded or dynamic) for gap analysis
- Frequency analysis of command patterns

---

### `/chronicle improve`

**Purpose:** Suggest improvements to `.github/copilot-instructions.md` based on friction.

**Behavior:**
- **Scoped to current repo/working directory** (unlike other subcommands)
- Looks for "friction signals":
  - Repeated test failures
  - Build errors requiring multiple attempts
  - User messages that corrected/redirected the agent
  - Recurring patterns across sessions
- Presents 3-5 specific recommendations with explanations
- Interactive: user selects which to apply (arrow keys + space to toggle)
- Creates/updates `.github/copilot-instructions.md` automatically

**Examples of what it detects:**
- Agent using `jest` when project uses `vitest`
- Import style mismatches
- Repeated wrong assumptions about project structure

**Data queries likely used:**
- `sessions` filtered by `repository` or `cwd`
- `turns` looking for correction patterns (user messages after errors)
- `forge_trajectory_events` with non-zero `exit_code` (failed commands)
- Pattern matching across multiple sessions for the same repo

---

### `/chronicle reindex`

**Purpose:** Rebuild the session store from raw session files.

**When needed:**
- Old sessions pre-dating the store
- After manually deleting a session directory
- After migrating session files to another machine
- After DB corruption or accidental deletion
- After unexpected termination (crash/power loss)

**Data source:** JSONL files in `~/.copilot/session-state/<session-id>/`

---

## Privacy Model

- All data stays local (`~/.copilot/` directory)
- Session data is sent to the AI model only when you invoke chronicle (same as any normal prompt)
- User can delete specific sessions by removing their directory from `~/.copilot/session-state/`
- Full wipe: delete everything under `~/.copilot/session-state/` then `/chronicle reindex`

---

## Free-form Session Queries

Beyond `/chronicle`, users can ask natural language questions about their history:
- "Have I worked on anything related to authentication?"
- "What type of tasks give me one-shot successes?"
- "How could I prompt in a way that costs less?"
- "What time of day am I most effective?"

These use the `search_index` FTS5 table and session metadata for context.

---

## Comparison: `/chronicle` vs Our `workflow-extractor`

| Aspect | `/chronicle` | Our `workflow-extractor` |
|---|---|---|
| **Interface** | Built-in slash command | External skill invoked by agent |
| **Subcommands** | `standup`, `tips`, `improve`, `reindex` | `dissect`, `patterns`, workflow clustering |
| **Focus** | Daily productivity (standups, tips, instruction improvements) | Deep analysis (structured session dissections, recurring pattern extraction) |
| **Output** | Inline text responses | Persistent `.md` files in `dissections/` and `workflows/` |
| **Processing** | Single LLM call with pre-fetched context | Multi-agent pipeline (generates prompts → dispatches Haiku subagents) |
| **Scope** | Quick, actionable insights | Deep retrospectives and pattern mining |
| **Time to value** | Seconds (one command) | Minutes (batch processing) |

### What `/chronicle` has that we don't

| Feature | Value | Implementation difficulty |
|---|---|---|
| `standup` — daily summary by branch/PR | High (daily use) | Low (query sessions + checkpoints by time) |
| `tips` — personalized usage coaching | Medium (periodic use) | Medium (need feature catalog + gap analysis) |
| `improve` — custom instruction suggestions | High (self-improving) | Medium (detect friction patterns, write instructions) |

### What we have that `/chronicle` doesn't

| Feature | Value |
|---|---|
| `dissect` — structured per-session breakdowns (goals, decisions, outcomes) | Deep understanding of individual sessions |
| `patterns` — cross-session pattern extraction into reusable workflow cards | Workflow automation/documentation |
| Batch subagent architecture | Cost-effective processing of many sessions |
| Persistent markdown output | Shareable, versionable artifacts |

---

## Inspiration / Ideas for Our Tool

### High-value additions we could build:

1. **`standup` subcommand** — Query sessions by time window, group by branch/repo, summarize with checkpoints. Low effort, high daily value.

2. **`improve` subcommand** — Detect friction (failed commands, corrections, repeated attempts) scoped to current repo. Generate custom instruction suggestions. This creates a powerful feedback loop.

3. **`tips` subcommand** — Analyze tool/feature usage gaps. Cross-reference with available skills and agents. Suggest underutilized capabilities.

4. **Free-form history queries** — We already have `session_store_sql` in our agent context. Could expose this more naturally.

### Architectural lessons:

- Chronicle keeps it simple: pre-fetch data → inject as context → let LLM synthesize
- No complex pipelines for quick insights (our dissect pipeline is better for deep analysis)
- Scoping matters: `improve` is repo-scoped, `standup`/`tips` are global
- Interactive selection UI for applying suggestions (improve command) increases adoption
