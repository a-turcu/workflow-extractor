# Pattern: Architecture Design → Brainstorming → Implementation Plan

**Frequency:** 9/39 sessions
**Shape:** User describes a problem or system requirement, brainstorming skill explores design options and trade-offs, user picks approach, then implementation planning begins.
**Relevant skills:** [skill:brainstorming], [skill:writing-plans], [skill:subagent-driven-development]
**Friction:** occasional — user sometimes rejects initial design proposals and requests different approaches; consensus-building takes multiple turns.

## Steps
1. user: describes system problem, architectural challenge, or feature requirement
2. user: [optional] invokes [skill:brainstorming] or requests design exploration
3. agent (in brainstorming context): presents 2-3 candidate approaches with trade-offs
4. agent: asks clarifying questions about constraints (performance, data volume, existing code patterns)
5. user: asks follow-up questions or rejects one approach
6. agent: refines options based on feedback
7. user: confirms choice or proposes hybrid approach
8. user: [optional] requests [skill:writing-plans] to create implementation roadmap
9. agent: generates structured plan with step-by-step tasks and TDD structure

## Example sessions
- Building a Config-Driven Data Pipeline for SFT Training Phase (turns 1-6)
- Designing dual-method bias evaluation framework (turns 1-8)
- Separated Assembly from Retry in Data Rewriting Pipeline (turns 1-12)
- Parallelizing Data Pipeline Tokenization with Job Array Strategy (turns 18-26)
- Switching Bias Inference from vLLM Serve to vLLM Run-Batch (turns 4-10)
- Fixing OOM in data pipeline merge-split with streaming and leakage resolution (turns 1-4)

## When to use
When starting greenfield features or major refactors. Especially valuable when the solution is not obvious and trade-offs (performance vs. complexity, data consistency vs. throughput) need to be explicitly explored before committing to implementation.

## Friction notes
- **Rejected designs:** User sometimes says "no, that's more complex than needed" or "that won't work because [constraint]"; agent refines options (sessions 18, 31, 36, 38).
- **Incomplete exploration:** Agent sometimes proposes only 2 options when 3 are viable; user may push back with "what about [alternative]?" (sessions 4, 22).
- **Consensus-building:** Some sessions require 3-4 rounds of refinement before agreement (sessions 18, 38).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 9/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Architecture Design → Brainstorming → Implementation Plan"
