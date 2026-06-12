# Pattern: User-Initiated Architectural Understanding

**Frequency:** 6/39 sessions
**Shape:** User asks "how does X work?" and agent explains the mechanism; user asks follow-up questions to understand edge cases, dependencies, and design decisions.
**Relevant skills:** none
**Friction:** none observed — this is typically a smooth information-transfer pattern.

## Steps
1. user: asks "how does [system/component] work?" or "what does [this step] do?"
2. agent: explains high-level mechanism (data flow, state transitions, decision logic)
3. user: asks follow-up questions (edge cases, failure modes, design rationale, constraints)
4. agent: provides deeper explanation
5. user: [optional] asks for examples or traces a specific scenario
6. agent: walks through concrete example or scenario
7. user: [optional] asks "why not [alternative approach]?"
8. agent: explains trade-offs or constraints that ruled out alternative

## Example sessions
- Refining rewriting pipeline prompts with task-specific rubric integration (turns 1-16)
- Debugging and refactoring data sampling to respect PRISM token budgets (turns 2-16)
- Understanding System Architecture → Investigative Q&A (turns 1-8, implied pattern)
- Diagnosing and fixing data rewriting pipeline completion validation (turns 9-22)
- Debugging and fixing type errors in data pipeline retry mechanism (turns 1-8)

## When to use
When user needs to build mental models of complex systems before making changes or decisions. Typically occurs early in sessions or when context-switching into unfamiliar code.

## Friction notes
None observed. Questions are genuine and agent responses are typically thorough. Communication flows smoothly.

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 6/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from User-Initiated Architectural Understanding"
