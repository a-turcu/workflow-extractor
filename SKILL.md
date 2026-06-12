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
  - extract patterns
  - find patterns
---

# Workflow Extractor

Analyzes your session history to find recurring workflow patterns.

**Skill location:** This skill lives in the directory containing this SKILL.md file. All paths below are relative to that directory (referred to as `$SKILL_DIR`). Determine `$SKILL_DIR` from the absolute path of this SKILL.md file.

## Overview

This skill has two stages:

1. **Dissect sessions** — generate a concise structured dissection (`# Session: …`) for each coding session, stored in `dissections/`.
2. **Extract patterns** — analyze the dissections to surface recurring interaction patterns, written as pattern cards in `workflows/`.

Run stage 1 first; stage 2 consumes its output.

## Dissect Sessions

Generate structured dissections of your coding sessions.

**IMPORTANT: Do NOT invoke any other skills (no using-superpowers, no brainstorming, etc.) when executing this. This skill is self-contained.**

### Execution Flow (for the agent)

When the user triggers this with "dissect my sessions" or similar:

**Step 1: Determine skill directory.** Find the absolute path of this SKILL.md and set `SKILL_DIR` to its parent directory.

**Step 2: Generate prompt files** (one command, produces JSON manifest):
```bash
cd $SKILL_DIR/src && python3.11 -m workflow_extractor.cli dissect --db ~/.copilot/session-store.db --since <SINCE> --project <PROJECT> --limit <LIMIT> --output-dir $SKILL_DIR/dissections/prompts/ --dissections-dir $SKILL_DIR/dissections/
```
Default: `--since` = 30 days ago, `--limit` = 10. Output is a JSON line with `{written, skipped, total, files: [{session_id, prompt_file}]}`. Sessions that already have a dissection in `--dissections-dir` are automatically skipped.

**Step 3: For each prompt file, dispatch a Haiku subagent:**
```
task(agent_type="task", model="claude-haiku-4.5", name="dissect-<session_id[:8]>",
     prompt="Read the file <prompt_file_path> and follow its instructions. Output ONLY the dissection markdown starting with `# Session:`. Write the result to $SKILL_DIR/dissections/<session_id>.md")
```

**CRITICAL: Do NOT read the prompt files yourself. Pass the file path to the subagent. This keeps prompts out of your context.**

Dispatch up to 3 subagents in parallel (background mode). Wait for completion, then dispatch next batch.

**Step 4: Clean up prompt files** — After all subagents finish:
```bash
rm -rf $SKILL_DIR/dissections/prompts/
```
Prompts are ephemeral intermediaries; only final dissections are kept.

**Step 5: Report summary** — List session IDs + titles from the written dissection files. Keep it brief (one line per session).

### Output location
- Prompt files (intermediate): `$SKILL_DIR/dissections/prompts/`
- Final dissections: `$SKILL_DIR/dissections/`

### Flags from user
- "since May 1" → `--since 2026-05-01`
- "only skill project" → `--project skill`
- "limit 3" → `--limit 3`
- "force" / "redo" → `--force` (overwrites existing)

### Manual CLI usage:
```bash
cd $SKILL_DIR/src
# Generate prompts
python3.11 -m workflow_extractor.cli dissect --since 2026-05-01 --limit 5 --output-dir ../dissections/prompts/
# Dry-run one session (print to stdout)
python3.11 -m workflow_extractor.cli dissect --session <id> --dry-run
```

## Extract Patterns

Extract recurring interaction patterns from existing dissections.

**IMPORTANT: Do NOT invoke any other skills when executing this. This skill is self-contained.**

### Execution Flow (for the agent)

When the user triggers with "extract patterns", "find patterns", or "what patterns do I use":

**Step 1: Determine skill directory** (same as dissect).

**Step 2: Generate patterns prompt** (one command, produces JSON manifest):
```bash
cd $SKILL_DIR/src && python3.11 -m workflow_extractor.cli patterns --dissections-dir $SKILL_DIR/dissections/ --output-dir $SKILL_DIR/workflows/
```
Output: `{"dissections_count": N, "prompt_file": "...", "output_dir": "..."}`

**Step 3: Dispatch a subagent to extract patterns:**
```
task(agent_type="task", model="claude-haiku-4.5", name="extract-patterns",
     prompt="Read the file <prompt_file> and follow its instructions. Output ONLY the pattern cards as markdown. Write each pattern to a separate file in <output_dir>/<pattern-name>.md")
```

**CRITICAL: Do NOT read the prompt file yourself. Pass the path to the subagent.**

**Step 3.5: Annotate patterns with skill-candidate flags:**
```bash
cd $SKILL_DIR/src && python3.11 -m workflow_extractor.cli candidates --patterns-dir $SKILL_DIR/workflows/ --no-ecosystem
```
This scans local skills (`~/.agents/skills/`) and annotates each pattern file with a `## Skill Candidate` section showing status (✅ Candidate, ⚠️ already installed, or 🔍 found in ecosystem). To also search the public ecosystem (requires npm/npx), omit `--no-ecosystem`.

**Step 4: Clean up prompt file:**
```bash
rm $SKILL_DIR/workflows/_patterns_prompt.md
```

**Step 5: Report summary** — List discovered patterns (name + frequency). Keep brief.

### Output location
- Pattern cards: `$SKILL_DIR/workflows/`

## Generate Skill

Generate a `SKILL.md` from a workflow pattern card by handing off to `writing-skills`.

**IMPORTANT: Do NOT invoke any other skills except `writing-skills` when executing this. This skill is self-contained up to that handoff.**

### When to invoke

When the user says "generate skill from <pattern-name>", "create a skill for <pattern>", or similar.

### Execution Flow

**Step 1: Find the pattern file.**
List files in `$SKILL_DIR/workflows/` to find the file matching the pattern name (use the slug, e.g. "job failure fix" → look for a file containing those words). Read it to confirm.

**Step 2: Extract context from the pattern file.**
From the pattern file, collect:
- Full pattern card content (name, steps, example sessions)
- Skill candidate status (from `## Skill Candidate` section if present) — **if the status is ⚠️ (already installed locally) or 🔍 (found in ecosystem), stop here** and report that this workflow is already covered by an existing skill, providing the skill name/install command from the candidate section.

**Step 3: Collect relevant dissections.**
For each session ID listed in the pattern's "Example sessions", check if `$SKILL_DIR/dissections/<session_id>.md` exists. Collect up to 5 dissection files.

**Step 4: Invoke `writing-skills` with this brief:**
```
task(agent_type="general-purpose", name="generate-skill-<slug>",
     prompt="Use the writing-skills skill to create a SKILL.md for the following workflow pattern.

PATTERN CARD:
<paste full content of pattern file>

EXAMPLE SESSIONS (for context on how this workflow actually plays out):
<paste up to 5 dissection file contents>

Save the resulting SKILL.md to $SKILL_DIR/generated-skills/<slug>/SKILL.md.
The skill should be self-contained, with clear triggers, and prescriptive execution instructions.")
```

**Step 5: Report** — Show the path to the generated SKILL.md and remind the user to review and test it before publishing.

