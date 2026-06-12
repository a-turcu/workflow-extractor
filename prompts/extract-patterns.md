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

## Friction signals

While scanning for patterns, also watch for **friction signals** — moments where the collaboration breaks or stalls. These are not the main output, but if a pattern routinely involves friction, call it out in the pattern card.

Friction signals include:
- **Direct corrections:** "no", "wrong", "that's not what I asked", "stop"
- **Redirections:** user points the agent to a different file/area/approach after the agent went off-track
- **Stated rules:** "from now on…", "always…", "never…", "remember to…"
- **Re-explanations:** user repeats context they already provided earlier in the session
- **Repeated mistakes within a session:** the agent makes the same class of error more than once after being corrected

A pattern is "friction-prone" if 50%+ of its example sessions exhibit one or more of these signals as a recurring step (not a one-off).

## Output Format

Produce one or more pattern cards in this exact format:

```
# Pattern: <short descriptive name>

**Frequency:** N/TOTAL sessions
**Shape:** <1-sentence summary of the interaction shape>
**Relevant skills:** <skills seen in sessions exhibiting this pattern, or "none">
**Friction:** <none | occasional | recurring> — <1 sentence: which signal(s), or "none observed">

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

## Friction notes
<Omit this section if Friction is "none". Otherwise: 2-4 bullets describing the recurring friction — what the agent tends to get wrong, what the user typically says to redirect, and (if visible) any verbatim rule the user stated. Quote sparingly.>
```

## File naming

When writing output, create one file per pattern. Derive the filename from the pattern name:
- Lowercase, replace spaces and special characters with hyphens
- Remove `→`, `/`, `(`, `)` and other punctuation
- Collapse multiple hyphens into one
- Strip leading/trailing hyphens
- Extension: `.md`

Example: "Job Failure → Root Cause Diagnosis → Fix Implementation" → `job-failure-root-cause-diagnosis-fix-implementation.md`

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
- Set **Friction** based on what the sessions actually show: "none" if the collaboration runs smoothly, "occasional" if 1-2 sessions show a correction, "recurring" if 50%+ of sessions involve the same kind of friction. Don't invent friction that isn't in the transcripts.

## Session Skeletons

Below are the session skeletons to analyze:

