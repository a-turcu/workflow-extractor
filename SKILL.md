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

Generate structured dissections of your coding sessions.

**IMPORTANT: Do NOT invoke any other skills (no using-superpowers, no brainstorming, etc.) when executing this. This skill is self-contained.**

### Execution Flow (for the agent)

When the user triggers this with "dissect my sessions" or similar:

**Step 1: Generate prompt files** (one command, produces JSON manifest):
```bash
cd /gpfs/home6/aturcu/skill/src && python3.11 -m workflow_extractor.cli dissect --db ~/.copilot/session-store.db --since <SINCE> --project <PROJECT> --limit <LIMIT> --output-dir /gpfs/home6/aturcu/skill/dissections/prompts/
```
Default: `--since` = 30 days ago, `--limit` = 10. Output is a JSON line with `{written, skipped, total, files: [{session_id, prompt_file}]}`.

**Step 2: For each prompt file, dispatch a Haiku subagent:**
```
task(agent_type="task", model="claude-haiku-4.5", name="dissect-<session_id[:8]>",
     prompt="Read the file <prompt_file_path> and follow its instructions. Output ONLY the dissection markdown starting with `# Session:`. Write the result to /gpfs/home6/aturcu/skill/dissections/<session_id>.md")
```

**CRITICAL: Do NOT read the prompt files yourself. Pass the file path to the subagent. This keeps prompts out of your context.**

Dispatch up to 3 subagents in parallel (background mode). Wait for completion, then dispatch next batch.

**Step 3: Report summary** — List session IDs + titles from the written dissection files. Keep it brief (one line per session).

### Output location
- Prompt files (intermediate): `dissections/prompts/`
- Final dissections: `dissections/`

### Flags from user
- "since May 1" → `--since 2026-05-01`
- "only skill project" → `--project skill`
- "limit 3" → `--limit 3`
- "force" / "redo" → `--force` (overwrites existing)

### Manual CLI usage:
```bash
cd /gpfs/home6/aturcu/skill/src
# Generate prompts
python3.11 -m workflow_extractor.cli dissect --since 2026-05-01 --limit 5 --output-dir ../dissections/prompts/
# Dry-run one session (print to stdout)
python3.11 -m workflow_extractor.cli dissect --session <id> --dry-run
```
