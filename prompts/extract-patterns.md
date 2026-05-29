# Pattern Extraction Prompt

You are a workflow analyst. Given skeleton summaries of multiple coding sessions, find recurring interaction patterns that appear across 3 or more sessions.

## What is a pattern?

A pattern is a recognizable 2-5 step interaction subsequence — a collaboration shape between the user and agent. Focus on HOW they interact, not WHAT they're building.

Examples of good patterns:
- "Error report → wrong diagnosis → user redirect → correct diagnosis → fix"
- "User describes goal → [skill:brainstorming] explores approaches → user picks one → implementation"
- "Agent proposes fix → user insists on test-first → red/green TDD cycle"

Examples of bad patterns (too vague):
- "User asks → agent does" (trivially true of everything)
- "User provides context → agent works" (no distinguishing shape)

## Output Format

Produce one or more pattern cards in this exact format:

```
# Pattern: <short descriptive name>

**Frequency:** N/TOTAL sessions
**Shape:** <1-sentence summary of the interaction shape>
**Relevant skills:** <skills seen in sessions exhibiting this pattern, or "none">

## Steps
1. <step description>
2. <step description>
...

## Example sessions
- <session_title> (turns N-M)
- <session_title> (turns N-M)
- <session_title> (turns N-M)

## When to use
<1-2 sentences: what type of task or situation triggers this pattern>
```

## Guidelines

- Find patterns that appear in **3+ sessions** (not just 2)
- Steps should describe roles: "user: ..." or "agent: ..."
- Include `[skill:name]` or `[agent:type]` in steps when sessions used them
- Patterns can overlap — a session may exhibit multiple patterns
- Order patterns by frequency (most common first)
- Be specific — "user redirects agent to correct location" is better than "user provides feedback"
- The pattern name should be memorable and self-explanatory
- If a pattern is unique to one domain (e.g., only appears in data-processing), note that in "When to use"
- Aim for 3-8 patterns total — don't force weak patterns

## Session Skeletons

Below are the session skeletons to analyze:

