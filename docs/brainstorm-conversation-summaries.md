# Brainstorm: Conversation-Level Extraction (Summaries Approach)

**Date:** 2026-05-29  
**Status:** Exploratory notes, not committed to

## Problem with Current Approach

The current extractor clusters sessions by skill/agent fingerprint. This produces workflow *shapes* ("you use brainstorming + writing-plans") but misses the *substance*:
- When the user insists on Red/Green TDD
- Why the user interrupted
- How the user redirected the agent
- Steering patterns within a conversation

## Proposed Alternative: Summarize Every Conversation, Extract Patterns

Instead of clustering by tool invocations, summarize each conversation with an LLM and look for recurring sub-conversation patterns.

### The Atom

Not "trigger → tool" (which converges to skill invocations) but rather **"agent behavior → user correction/steering"**:
- Agent proposes implementation → user demands tests first
- Agent produces large change → user interrupts, asks for smaller commits
- Agent makes assumption → user corrects with one-liner
- Conversation stalls → user reframes problem from scratch
- Agent over-engineers → user says YAGNI

These are **interaction patterns** — how the user collaborates with the agent, not which tool they reach for.

### Key Insight

The extraction prompt should specifically look for *steering moments* (corrections, insistences, redirections, interruptions) — not general summaries. A generic "summarize this" prompt would still surface tool-level noise.

### Concerns

1. **What's meaningful** — interaction principles like "insists on TDD", "prefers iterative commits", "redirects over-engineering"
2. **Cost** — summarizing 50-100 sessions is trivial ($1-5)
3. **Mission fit** — better than current approach; directly serves "all user messages matter" principle

### Risk: Convergence to Skill Invocations

If the atom is defined as "trigger → action", many patterns will collapse to "trigger → skill". The interesting layer is *how* the user uses the skill, not *that* they use it.

## Next Steps

Exploring a simpler approach first: per-conversation dissection (summary + category + skeleton + skill/agent flow). See separate notes.
