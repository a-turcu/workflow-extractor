"""Dissection prompt template builder.

Builds the LLM prompt from formatted session turns and metadata,
instructing the model to produce a structured session dissection.
"""


def build_dissect_prompt(formatted_turns: str, metadata: dict) -> str:
    """Build a dissection prompt for the LLM.

    Args:
        formatted_turns: Pre-formatted string of session turns.
        metadata: Dict with keys: project, branch, duration_minutes, turn_count,
                  files_edited, files_created, commits, skills_used, agents_used.

    Returns:
        Complete prompt string ready to send to an LLM.
    """
    skills_list = ", ".join(metadata.get("skills_used", [])) or "none"
    agents_list = ", ".join(metadata.get("agents_used", [])) or "none"
    files_edited = ", ".join(metadata.get("files_edited", [])) or "none"
    files_created = ", ".join(metadata.get("files_created", [])) or "none"
    commits = ", ".join(metadata.get("commits", [])) or "none"

    system_instructions = """\
You are a session analyst. Given a coding session transcript and metadata, produce a concise structured dissection.

## Output Format

Produce exactly this markdown structure:

```
# Session: <descriptive title summarizing what was accomplished>

**Category:** <1-2 situational tags>
**Skills:** <list with turn numbers where each skill was invoked>
**Agents:** <list with turn numbers and brief context for each agent>
**Flow:** <brief description of skill/agent transitions and relationships>

## Skeleton
1. user: <one-line description of what they did>
2. agent: <one-line description of what it did>
...
```

## Guidelines

- **Category** should be situational. Choose from: greenfield feature, production debugging, legacy refactor, CI/pipeline fix, design/planning, exploration, data processing, documentation, devops, quick fix. Use 1-2 tags.
- **Skills** and **Agents**: list each with the turn number(s) where they appear. If none were used, write "none".
- **Flow**: describe relationships between skills and agents — what triggered what, transitions, not just a flat list.
- **Skeleton** lines are free-form but concise (one line each). Keep it scannable.
- Highlight notable moments naturally (redirections, insistences, pivots) without forced taxonomy.
- If a turn is trivial (e.g., "user says yes"), fold it into the previous line rather than giving it its own entry.
- Do not invent information not present in the transcript."""

    metadata_block = f"""\
## Session Metadata

- **Project:** {metadata.get("project", "unknown")}
- **Branch:** {metadata.get("branch", "unknown")}
- **Duration:** {metadata.get("duration_minutes", "?")} minutes
- **Turns:** {metadata.get("turn_count", "?")}
- **Files edited:** {files_edited}
- **Files created:** {files_created}
- **Commits:** {commits}
- **Skills used:** {skills_list}
- **Agents used:** {agents_list}"""

    turns_block = f"""\
## Session Transcript

{formatted_turns}"""

    return f"""{system_instructions}

{metadata_block}

{turns_block}

Produce the dissection now."""
