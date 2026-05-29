# Design: Per-Conversation Dissection Approach

**Date:** 2026-05-29  
**Status:** Agreed direction — ready for implementation planning

## Concept

Two-layer pipeline that replaces the current tool-counting/clustering approach.

### Layer 1: Dissect (per session)

For each conversation, produce a structured dissection:
- **Summary** — what the session was about
- **Category** — situational tags (e.g., "greenfield feature", "production debugging", "legacy refactor", "CI fix", "design/planning"). 1-2 tags, loose set, LLM-assigned. Optimized for filtering ("show me how this person handles bugs").
- **Skeleton** — free-form, one line per turn, concise but not forced into a taxonomy. LLM naturally highlights what's notable. Structured enough to be scannable and comparable across sessions.
- **Skills/agents used** — which ones, in what order, transitions between them (did brainstorming lead to writing-plans? did a failure trigger debugging?)

### Layer 2: Discover patterns (across sessions)

- Group dissections by category
- Feed all skeletons per group to LLM: "find recurring 2-5 step subsequences appearing in 3+ sessions"
- Output: pattern cards (shape, frequency, example sessions)
- Bottom-up discovery — no seed set, patterns emerge from data

Patterns are **sub-skeleton fragments** — smaller than a full session. Examples:
- "TDD enforcement": agent proposes implementation → user insists on test-first → red/green cycle
- "Investigation redirect": agent investigates wrong area → user points to correct location → root cause found

## Architecture

```
Layer 1:
  Python reads session store → prepares turn-level input → LLM produces dissection
  Output: one .md per session in dissections/

Layer 2:
  Python reads dissections → groups by category → LLM finds recurring sub-patterns
  Output: pattern cards in workflows/
```

Both layers: LLM-assisted, human-curated. Can build incrementally (Layer 1 is useful alone).

## What to Feed the LLM (Layer 1)

Per turn, include:
- **User messages:** verbatim (they're short)
- **Agent reasoning text:** include for now — measure token/latency impact, compress later if needed
- **Agent tool calls:** structured shorthand — tool name + target (file path, command), skip tool outputs (file contents, command stdout)
- **Skill/agent metadata:** which skills invoked, which agents delegated to

### Example input shape:

```
Turn 1 [user]: "the tokenizer script is leaking memory, here's the log: ..."
Turn 2 [agent reasoning]: "Let me investigate the batch iterator..."
Turn 2 [agent actions]: view(src/tokenizer.py), grep("batch_size", src/), bash(python -m memory_profiler run.py)
Turn 3 [user]: "check the batch iterator not the tokenizer"
Turn 4 [agent reasoning]: "You're right, the issue is likely in..."
Turn 4 [agent actions]: view(src/batch_iter.py), edit(src/batch_iter.py)
```

### Example dissection output:

```markdown
# Session: Fix tokenizer memory leak
**Category:** production debugging
**Skills:** test-driven-development (turn 5)
**Agents:** software-engineer (turn 6, delegated by TDD)
**Flow:** investigation → user redirect → TDD → software-engineer

## Skeleton
1. user: describes memory leak in batch processing, pastes log
2. agent: investigates tokenizer module (3 files, profiler)
3. user: redirects — "it's the batch iterator, not the tokenizer"
4. agent: finds unbounded buffer in batch_iter.py
5. user: insists on red/green TDD before fix
6. agent: writes failing test, implements fix, test passes
7. user: requests atomic commit
```

## Design Decisions

- **Free-form skeleton, no forced taxonomy.** Avoids reductionism. LLM describes turns naturally; patterns emerge from reading many dissections, not from pre-categorizing.
- **Keep agent reasoning text for now.** Measure token cost per session. Compress later if too expensive (stripping reasoning saves ~40-60% tokens).
- **Categories are situational, not technical.** Optimized for what someone would search for, not a dev taxonomy.
- **Patterns are sub-conversation fragments.** The atom is smaller than a full session — a recurring 2-5 step subsequence.
- **Bottom-up discovery.** No seed patterns; the LLM finds them from the data.
- **Incremental build.** Layer 1 first (useful alone as browsable session logs). Layer 2 after enough dissections exist.

## Advantages Over Current Approach

- Captures *how* you work, not just *what tools* you use
- Sub-conversation granularity
- Free-form — doesn't pre-decide what's important
- Same LLM infrastructure (no external APIs)
- Better alignment with mission statement ("all user messages matter")
