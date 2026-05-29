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

Generate structured dissections of your coding sessions. When triggered, the skill:
1. Runs the Python CLI to generate prompts from the session store
2. Dispatches a Haiku subagent per session to produce the dissection
3. Writes final dissections to `./dissections/`

### Manual usage (prompt generation only):

```bash
# Generate prompt files for all sessions
python src/workflow_extractor/cli.py dissect --output-dir ./dissections/prompts/

# Dry-run for a specific session
python src/workflow_extractor/cli.py dissect --session <id> --dry-run

# Filter by date or project
python src/workflow_extractor/cli.py dissect --since 2026-05-01 --project myproject --limit 10
```

### Automated usage (via skill trigger):

Say "dissect my sessions" or "dissect session <id>" and the skill handles everything:
- Generates prompts via Python CLI
- Delegates each dissection to a fast/cheap subagent (Haiku)
- Writes results to `./dissections/`
- Reports summary when done
