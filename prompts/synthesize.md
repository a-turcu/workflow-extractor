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
