---
name: workflow-extractor
version: 0.1.0
description: |
  Extracts recurring workflow patterns from your Copilot CLI session history
  and generates structured dissections of individual sessions.
  Detects which skills, agents, and tool combinations you use repeatedly,
  then generates one shareable .md file per workflow pattern. Use when asked
  to "extract my workflows", "generate workflow cards", "dissect my sessions",
  or "what patterns do I use".
triggers:
  - extract my workflows
  - generate my workflow cards
  - what patterns do I use
  - show my workflow patterns
  - dissect my sessions
  - dissect session
  - create session dissections
---

# Workflow Extractor

Analyzes your session history to find recurring workflow patterns.

## Usage

Run the extraction pipeline:

```bash
python src/workflow_extractor/cli.py --db ~/.copilot/session-store.db --json
```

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

## Dissect Sessions

Generate structured dissections of your coding sessions. When triggered:

### Execution Flow (for the agent)

When the user triggers this with "dissect my sessions" or similar:

1. **Generate prompts** — Run the Python CLI to produce prompt strings:
   ```bash
   cd /gpfs/home6/aturcu/skill/src && python3.11 -c "
   import json
   from workflow_extractor.dissect import dissect_all
   results = dissect_all('~/.copilot/session-store.db', since='<SINCE>', project='<PROJECT>', limit=<LIMIT>)
   for r in results:
       print(json.dumps({'session_id': r['session_id'], 'prompt_length': len(r['prompt'])}))
   "
   ```
   Use user-provided filters (--since, --project, --limit) or sensible defaults (since=last month, limit=10).

2. **Dissect each session** — For each session, dispatch a task agent with model `claude-haiku-4.5`:
   ```
   task(agent_type="task", model="claude-haiku-4.5", prompt=<the prompt string>)
   ```
   The prompt string is obtained by calling `dissect_session(db_path, session_id)` in Python.
   Tell the subagent: "Follow the instructions in this prompt. Output ONLY the dissection markdown starting with `# Session:`"

3. **Write results** — Write each dissection to `dissections/{session_id}.md` using the write tool.

4. **Report** — Tell the user how many sessions were dissected and list them with their titles.

### Skipping already-dissected sessions

Check if `dissections/{session_id}.md` already exists. Skip unless user says `--force`.

### Manual usage (prompt generation only):

```bash
# Generate prompt files for all sessions
python3.11 src/workflow_extractor/cli.py dissect --output-dir ./dissections/prompts/

# Dry-run for a specific session
python3.11 src/workflow_extractor/cli.py dissect --session <id> --dry-run

# Filter by date or project
python3.11 src/workflow_extractor/cli.py dissect --since 2026-05-01 --project myproject --limit 10
```
