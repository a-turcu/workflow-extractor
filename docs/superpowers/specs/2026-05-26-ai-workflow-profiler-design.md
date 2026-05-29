# Design: AI Workflow Profiler

## Overview

A hybrid tool (structured extraction + LLM summarization) that analyzes a developer's past conversations with AI coding agents, extracts workflow patterns, and generates a shareable profile describing how they use AI in their day-to-day work.

The tool is itself a skill/agent invokable from within the coding harness (starting with GitHub Copilot CLI). It reads the local session store, runs structured extraction, then uses the LLM to generate narrative insights and a shareable profile.

## Goals

- Surface **generalized patterns** of how the developer uses AI, illustrated with **anonymized concrete examples**
- Enable easy sharing with colleagues for educational/peer-learning purposes
- Track evolution of usage over time
- No scoring, no ranking, no competition — purely descriptive and reflective

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Invocation Layer                    │
│         (Copilot CLI skill / agent command)           │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│              Structured Extraction Layer              │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐ │
│  │ Session Stats │  │Pattern Detect│  │ Inventory │ │
│  │ (SQL queries) │  │ (heuristics) │  │ (fs scan) │ │
│  └──────────────┘  └──────────────┘  └───────────┘ │
└─────────────────────┬───────────────────────────────┘
                      │ structured JSON
                      ▼
┌─────────────────────────────────────────────────────┐
│            Compression & Preparation Layer            │
│                                                      │
│  Per session:                                        │
│  - Full user messages (high-signal, short)           │
│  - Truncated assistant responses (~100 chars)        │
│  - Checkpoint summaries (pre-condensed)              │
│  - Structured metadata from extraction layer         │
└─────────────────────┬───────────────────────────────┘
                      │ compressed session views
                      ▼
┌─────────────────────────────────────────────────────┐
│              LLM Summarization Layer                  │
│                                                      │
│  - Classify task types per session                   │
│  - Extract workflow narratives                       │
│  - Identify corrections/rejections/interruptions     │
│  - Detect collaboration style                        │
│  - Generate shareable insights                       │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│                   Output Layer                        │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐ │
│  │ Profile Page  │  │ TIL Snippets │  │  Reports  │ │
│  │  (markdown)   │  │  (shareable) │  │ (periodic)│ │
│  └──────────────┘  └──────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────┘
```

## Component Design

### 1. Structured Extraction Layer

Runs purely on the session store database + filesystem. No LLM needed. Produces a JSON structure of facts.

#### 1.1 Session Statistics (SQL)

```python
# Extracted per-session:
{
  "session_id": "...",
  "timestamp": "2026-05-01T08:34:00Z",
  "day_of_week": "Thursday",
  "hour": 8,
  "duration_minutes": 47,
  "turn_count": 12,
  "branch": "feature/data-processing",
  "project_dir": "rl-finetuning",
  "files_created": 3,
  "files_edited": 5,
  "file_extensions": [".py", ".yaml", ".sh"],
  "commits_produced": 2,
  "has_checkpoint": true
}

# Aggregated:
{
  "total_sessions": 101,
  "date_range": ["2026-03-23", "2026-05-26"],
  "sessions_per_week": [12, 14, 5, 3, 3, 22, 2, 9, 21, 10],
  "avg_turns_per_session": 7.8,
  "peak_hours": [8, 9, 10, 14, 15],
  "peak_days": ["Tuesday", "Wednesday", "Thursday"],
  "projects": {"rl-finetuning": 56, "instruction-finetuning": 8, ...},
  "languages": {".py": 62, ".yaml": 15, ".sh": 12, ...}
}
```

#### 1.2 Pattern Detection (text heuristics on turns)

Patterns that can be detected without LLM by matching known strings:

```python
# Skill invocations (literal strings in conversation)
SKILL_PATTERNS = {
  "brainstorming": r'skill-context name="brainstorming"',
  "writing-plans": r'skill-context name="writing-plans"',
  "systematic-debugging": r'skill-context name="systematic-debugging"',
  "test-driven-development": r'skill-context name="test-driven-development"',
  "using-superpowers": r'/superpowers:using-superpowers',
  # ... all installed skills
}

# Agent delegations (in assistant responses)
AGENT_PATTERNS = {
  "software-engineer": r'agent_type.*software-engineer',
  "rubber-duck": r'agent_type.*rubber-duck',
  "testing-engineer": r'agent_type.*testing-engineer',
  # ... all configured agents
}

# Conversation shape signals
SHAPE_SIGNALS = {
  "quick_question": turn_count == 1,
  "correction": user_msg_length < 50 and follows_long_assistant_response,
  "specification": user_msg_length > 500,
  "interruption": user_msg starts mid-assistant-flow (detectable from context),
  "multi_step_workflow": checkpoint exists,
  "exploration": no files edited, no commits
}
```

#### 1.3 Toolkit Inventory (filesystem scan)

```python
{
  "installed_skills": ["brainstorming", "writing-plans", ...],  # 14 total
  "installed_agents": ["software-engineer", "data-engineer", ...],  # 7 + 1
  "skills_actually_used": ["brainstorming", "using-superpowers"],  # from sessions
  "agents_actually_used": ["software-engineer"],
  "skills_never_used": ["systematic-debugging", "test-driven-development", ...],
  "usage_rate": 0.21  # 3/14 skills used
}
```

### 2. Compression & Preparation Layer

Transforms raw session data into a token-efficient format for LLM consumption.

**Per session, produce:**

```python
{
  "metadata": {  # from extraction layer
    "date": "2026-05-01",
    "project": "rl-finetuning",
    "branch": "feature/data-processing",
    "duration": "47 min",
    "turns": 12,
    "skills_used": ["brainstorming"],
    "files_touched": ["samplers.py", "config.yaml", "nemotron_ptv1.py"],
    "commits": 1
  },
  "user_messages": [  # FULL text — these are the high-signal part
    "I want to build a config-driven data pipeline...",
    "why did the sampling job fail?",
    "no, use token-aware sampling instead",
    ...
  ],
  "assistant_summaries": [  # first ~100 chars of each response
    "Diagnosed root cause: openthoughts_math target 8M exceeds...",
    "Created nemotron_ptv1.py downloader and registered in...",
    ...
  ],
  "checkpoint_summary": "Removed redundant tokenization steps..."  # if exists
}
```

**Batching strategy:** Group sessions into batches of ~10-20 (depending on total token size) for LLM processing. Target: keep each LLM call under 8K input tokens.

### 3. LLM Summarization Layer

The LLM receives batches of compressed sessions plus the structured extraction results and is prompted to produce:

#### 3.1 Per-session classification

```python
{
  "session_id": "...",
  "task_type": "debugging",  # feature | debugging | refactoring | docs | exploration | setup | review
  "complexity": "high",  # low | medium | high
  "collaboration_style": "directive",  # directive | exploratory | corrective | delegating
  "notable_patterns": [
    "Provided error logs upfront before asking for diagnosis",
    "Redirected approach mid-session from weight rebalancing to token-aware sampling"
  ]
}
```

#### 3.2 Cross-session pattern synthesis

Given all session classifications + structured stats, the LLM identifies recurring patterns:

```markdown
## Your Workflow Patterns

### Feature Development
You typically follow a brainstorming → specification → implementation flow.
You provide detailed specs upfront (avg 300+ word first messages for feature work).
Example: Built a streaming data downloader by describing the schema requirements
and letting the agent handle file structure decisions.

### Debugging
You lead with symptoms and logs, ask for root cause analysis before fixes.
You redirect when the agent's first diagnosis is too shallow.
Example: SLURM job failure — provided error output, rejected surface-level fix,
pushed for deeper investigation of row-vs-token mismatch.

### Corrections & Steering
You interrupt about 1 in 4 sessions to redirect approach.
Your corrections tend to be architectural ("use X approach instead")
rather than cosmetic ("rename this variable").
```

#### 3.3 Shareable insight generation (TIL snippets)

```markdown
💡 "I've been using a brainstorming-first workflow for new features — spending
5-10 minutes clarifying requirements with the AI before any code gets written.
This front-loads the thinking and reduces mid-implementation pivots."

💡 "When debugging, I've found that pasting the full error log in my first
message (rather than describing the problem abstractly) cuts resolution time
roughly in half."
```

### 4. Output Layer

#### 4.1 Profile Page (primary output)

A markdown document with sections:

```markdown
# AI Workflow Profile — [username]

## At a Glance
- Active since: March 2026 (2 months)
- Sessions: 101 | Turns: 452 | Commits via AI: 45
- Primary projects: rl-finetuning (56%), instruction-finetuning (8%)
- Languages: Python (61%), YAML (15%), Shell (12%)
- Peak hours: 8-10 AM, 2-4 PM

## My Toolkit
- **Skills used:** brainstorming, using-superpowers, writing-plans
- **Agents used:** software-engineer
- **Untapped:** systematic-debugging, test-driven-development, rubber-duck (...)

## How I Work With AI

### Collaboration Style
[LLM-generated narrative about overall approach]

### Feature Development
[Pattern + anonymized example]

### Debugging
[Pattern + anonymized example]

### Corrections & Steering
[Pattern + anonymized example]

## Growth Over Time
- Weeks 12-14: Mostly setup and exploration (short sessions, few commits)
- Weeks 17-20: Heavy feature development (long sessions, many commits)
- Week 20: Started using brainstorming skill for new features

## Insights to Share
[3-5 TIL snippets]
```

#### 4.2 TIL Snippets

Standalone paragraphs suitable for pasting into Slack/Teams. Generated from patterns that would be interesting or educational to colleagues.

#### 4.3 Periodic Reports (optional, future)

Weekly/monthly diffs showing what changed in the profile — new patterns adopted, projects shifted, workflow evolution.

## Invocation Design

The tool is a **Copilot CLI skill** that can be invoked:

```
User: "Generate my AI workflow profile"
→ skill: ai-workflow-profiler
→ runs extraction → compression → LLM summarization → outputs profile
```

Options:
- `--since <date>` — only analyze sessions from a given date
- `--project <name>` — filter to a specific project
- `--format markdown|html` — output format
- `--quick` — skip LLM layer, produce stats-only profile

Estimated runtime:
- Structured extraction: <5 seconds (SQL + filesystem)
- Compression: <2 seconds
- LLM summarization: 30-90 seconds (depending on session count and batching)

## Data Flow Summary

```
Session Store (SQLite)     Filesystem (~/.copilot/)
       │                          │
       ▼                          ▼
 SQL queries              Skill/agent inventory
       │                          │
       └──────────┬───────────────┘
                  ▼
        Structured JSON (facts)
                  │
                  ▼
        Compress sessions (user msgs + metadata)
                  │
                  ▼
        LLM calls (batched, ~8K tokens each)
                  │
                  ▼
        Profile + TIL snippets + report (markdown)
```

## Scope & Non-Goals

**In scope (v1):**
- GitHub Copilot CLI session store as data source
- Single-user, local analysis
- Markdown profile output
- TIL snippet generation
- Basic time-series (growth over time)

**Not in scope (v1):**
- Multi-agent support (Claude Code, Cursor, etc.)
- Cloud hosting of profiles
- Team aggregation
- Real-time tracking
- Privacy/anonymization controls (deferred per user request)
- Periodic/scheduled runs

## Open Design Decisions

1. **Where does the profile live?** Options: written to project dir, to `~/.copilot/profile/`, or to a `docs/` folder. Suggestion: `~/.copilot/profile/workflow-profile.md` with optional copy to project.

2. **How often should it be regenerated?** Could be on-demand only (user invokes when they want), or offer a "diff since last run" mode.

3. **Should extraction results be cached?** If the structured extraction JSON is persisted, subsequent runs only need to process new sessions. This would make re-runs fast and cheap.

4. **Batching strategy for LLM calls.** With 101 sessions, ~10 per batch = ~10 LLM calls. Could be parallelized. Should there be a "full reanalysis" vs "incremental" mode?
