# Design: Workflow Extractor Tool

## Overview

A Copilot CLI skill that reads the local session store, detects recurring workflow patterns via heuristics + LLM synthesis, and outputs one `.md` file per detected workflow pattern.

**Invocation:** `"Extract my workflows"` or `"Generate my workflow cards"`

**Output:** One markdown file per detected workflow in `./workflows/`

## Pipeline

```
Session Store (SQLite)
       │
       ▼
[1] Structured Extraction (SQL + regex)
    → Per-session fingerprint: skills, agents, tools, turn count,
      files, commits, duration, all user messages
       │
       ▼
[2] Candidate Grouping (heuristics)
    → Cluster sessions by (skills_used, agents_used) tuple
    → Filter: minimum 3 sessions per cluster
       │
       ▼
[3] LLM Pattern Synthesis (batched)
    → Input: clustered session fingerprints + all user messages
    → Output: named workflow, when-to-use, step sequence
       │
       ▼
[4] Output Generation
    → One .md file per workflow pattern
    → Written to ./workflows/
```

## Step 1: Structured Extraction

Runs SQL queries + regex against session store. Produces one fingerprint per session.

### Per-session fingerprint schema

```python
{
  "session_id": "8b371792-...",
  "created_at": "2026-05-01T08:34:00Z",
  "duration_minutes": 47,
  "project": "rl-finetuning",
  "branch": "feature/data-processing",
  
  # From turns table
  "turn_count": 14,
  "user_messages": [          # ALL user messages, full text
    "the tokenization script in ...",
    "for 27B tokens?",
    "also change the names to test instead of val",
    ...
  ],
  
  # From session_files table
  "files_edited": 5,
  "files_created": 3,
  "file_extensions": [".py", ".sh", ".yaml"],
  
  # From session_refs table
  "commits": 2,
  
  # From regex on assistant responses
  "skills_used": ["brainstorming"],
  "agents_used": ["software-engineer", "explore"],
  "dominant_tools": ["edit", "bash", "grep"]  # top 3 by frequency
}
```

### Skill/agent detection (regex patterns on assistant_response)

```python
SKILL_PATTERNS = {
  "brainstorming": r'skill-context name="brainstorming"',
  "writing-plans": r'skill-context name="writing-plans"',
  "systematic-debugging": r'skill-context name="systematic-debugging"',
  "test-driven-development": r'skill-context name="test-driven-development"',
  "using-superpowers": r'skill-context name="using-superpowers"',
  "executing-plans": r'skill-context name="executing-plans"',
  "verification-before-completion": r'skill-context name="verification-before-completion"',
}

AGENT_PATTERNS = {
  "software-engineer": r'"agent_type":\s*"software-engineer"',
  "data-engineer": r'"agent_type":\s*"data-engineer"',
  "testing-engineer": r'"agent_type":\s*"testing-engineer"',
  "rubber-duck": r'"agent_type":\s*"rubber-duck"',
  "explore": r'"agent_type":\s*"explore"',
  "research": r'"agent_type":\s*"research"',
  "general-purpose": r'"agent_type":\s*"general-purpose"',
}

TOOL_PATTERNS = {
  "edit": r'invoke name="edit"',
  "create": r'invoke name="create"',
  "bash": r'invoke name="bash"',
  "grep": r'invoke name="grep"',
  "glob": r'invoke name="glob"',
  "view": r'invoke name="view"',
  "task": r'invoke name="task"',
  "sql": r'invoke name="sql"',
}
```

## Step 2: Candidate Grouping

### Primary grouping: skill/agent combination

Sessions are clustered by their `(skills_used, agents_used)` tuple. Each unique combination forms a candidate workflow group.

**Minimum cluster size: 3 sessions.**

Examples of resulting clusters:
- `(brainstorming + writing-plans, software-engineer)` → 5 sessions
- `(none, none)` → 30 sessions (direct coding, no skills/agents)
- `(brainstorming, explore)` → 4 sessions

### Secondary signal: user message characteristics

Within each cluster, note aggregate patterns:
- Avg first-message length (short question vs. detailed spec)
- Presence of correction language ("no", "instead", "actually", "disregard")
- Presence of exploration language ("look at", "check if", "what about")
- Presence of meta-commands ("commit", "output to file", "run tests")

These feed into the LLM step as additional context, not as grouping criteria.

## Step 3: LLM Pattern Synthesis

### Input per cluster

```json
{
  "cluster_id": "brainstorming+writing-plans__software-engineer",
  "session_count": 5,
  "sessions": [
    {
      "session_id": "...",
      "project": "rl-finetuning",
      "duration_minutes": 45,
      "turn_count": 14,
      "files_edited": 5,
      "commits": 2,
      "user_messages": ["...", "...", "..."]
    },
    ...
  ],
  "aggregate": {
    "avg_turns": 12,
    "avg_duration": 40,
    "correction_signals": 4,
    "exploration_signals": 7,
    "projects": ["rl-finetuning", "instruction-finetuning"]
  }
}
```

### LLM prompt

```
You are analyzing a developer's recurring workflow patterns with AI coding agents.

Below are {N} sessions that share a similar tool/skill usage pattern. 
All user messages from each session are included — they show how the 
developer interacts: specifications, corrections, explorations, pivots.

Your task:
1. Name this workflow (3-5 words, descriptive)
2. Describe when it's used (1-2 sentences)
3. List the workflow steps in sequence — what the user does, what 
   skills/agents handle, including interaction patterns (corrections, 
   explorations, pivots if they recur)
4. Note any distinctive interaction style (e.g., "user provides detailed 
   spec upfront then delegates" or "user explores multiple approaches 
   before committing to one")

Output as structured markdown.

Sessions:
{cluster data}
```

### Batching strategy

- Target: <8K input tokens per LLM call
- User messages are compact (avg ~1K chars per session for real input)
- 5-session cluster ≈ 5K tokens → fits in single call
- Larger clusters: sample representative sessions (pick diverse projects/dates)

## Step 4: Output Generation

### File naming

`./workflows/{slugified-workflow-name}.md`

Example: `./workflows/spec-first-feature-development.md`

### Output template

```markdown
# {Workflow Name}

## When to use
{1-2 sentences from LLM describing the context/task type}

## Workflow steps
1. **{Step label}** — {Description, who does it (user/skill/agent)}
2. ...

## Skills & agents used
- Skills: `skill-a`, `skill-b`
- Agents: `agent-x`, `agent-y`
- Key tools: edit, bash, grep

## Usage stats
- Sessions: {N} ({date range})
- Projects: {list}
- Avg turns: {X} | Avg duration: {Y} min
- Files touched: avg {Z} per session
- Commits produced: {N} of {M} sessions
```

## Configuration

| Option | Default | Description |
|---|---|---|
| `--output-dir` | `./workflows/` | Where to write .md files |
| `--min-cluster` | `3` | Minimum sessions to form a pattern |
| `--since` | (all time) | Only analyze sessions from this date |
| `--project` | (all) | Filter to specific project directory |

## Scope & Constraints

**In scope (v1):**
- Read from Copilot CLI session store only
- Detect patterns from skill/agent usage combinations
- LLM-assisted naming and description
- Factual usage stats only (no quality judgments)
- No anonymization (added later)

**Not in scope (v1):**
- Sessions with no skills/agents used (the "direct coding" cluster)
- Publishing/sharing mechanism
- Incremental updates (full re-extraction each run)
- Multi-user aggregation

## Estimated Runtime

- Step 1 (SQL + regex): <5 seconds
- Step 2 (grouping): <1 second
- Step 3 (LLM): 15-60 seconds (depends on cluster count)
- Step 4 (file writing): <1 second

Total: ~30 seconds for a typical run.

## Open Decisions

1. **Should the "no skills/agents" cluster be analyzed?** These are direct-coding sessions (user + AI, no skill invocations). They're the majority (~60% of sessions) but lack the skill/agent signal that makes workflows shareable. Could still detect patterns from user message style alone. Deferred to v2.

2. **What about single-session workflows?** A developer might use a unique skill combination only once but it was highly effective. Current minimum-3 filter excludes these. Could add a `--include-singles` flag later.

3. **Should the tool also detect anti-patterns?** Sessions with many corrections/pivots/abandoned directions could be flagged as "workflows that didn't work." Deferred — requires quality judgment we're avoiding in v1.
