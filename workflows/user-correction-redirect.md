# Pattern: User Correction and Redirect

**Frequency:** 6/39 sessions
**Shape:** Agent proposes approach or direction and user disagrees, offering correction or alternative. Agent accepts correction and pivots strategy.
**Relevant skills:** none
**Friction:** recurring — this IS a friction signal; user redirection typically indicates agent has misunderstood the goal or proposed suboptimal approach.

## Steps
1. agent: proposes approach, architecture, or next steps
2. user: says "no" or "that won't work because [reason]" or "try [different approach] instead"
3. agent: acknowledges feedback
4. agent: pivots to user's suggested direction
5. user: confirms new direction or provides additional constraints
6. agent: proceeds with user-approved strategy

## Example sessions
- Diagnosing and fixing bias job failure with crash recovery and checkpointing (turns 7-8)
- Debugging and refactoring data sampling to respect PRISM token budgets (turns 11-14)
- Debugging and fixing data rewriting pipeline validator crash with fallback recovery (turns 16-19)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 16-18, 33-35, 50-54)

## When to use
This pattern itself is not a "use case"—it's a friction signal indicating the collaboration hit a misalignment. It's inevitable in exploratory work but frequency can indicate whether agent is building accurate mental models of user intent.

## Friction notes
- **Misunderstanding root problem:** Agent sometimes proposes optimization for wrong bottleneck; user says "that's not the issue" (sessions 5, 19, 38).
- **Design disagreement:** Agent proposes architectural change that user rejects as too complex or wrong direction (sessions 18, 31, 38).
- **Repeated redirects:** When 3+ redirects occur in a single session, indicates systemic misalignment; user may eventually say "let me explain what I actually want" (sessions 38).
- **Unstated constraints:** User redirects because agent didn't ask about a constraint; user says "we already use X for this, so use X here too" (sessions 24, 36).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 6/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from User Correction and Redirect"
