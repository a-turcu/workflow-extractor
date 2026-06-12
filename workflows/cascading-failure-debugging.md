# Pattern: Cascading Failure Debugging

**Frequency:** 7/39 sessions
**Shape:** First fix is applied, then error rerun reveals a second issue, which is fixed, revealing a third issue, etc. Each fix enables the next failure to surface.
**Relevant skills:** none
**Friction:** recurring — user often becomes frustrated after the 3rd+ cascade and may challenge agent ("why didn't you see this earlier?" or "is there a pattern I'm missing?"); agent sometimes runs out of ideas mid-cascade.

## Steps
1. user: reports initial error
2. agent: diagnoses root cause A and proposes fix
3. user: approves and executes fix
4. user: reruns or continues execution → error B surfaces
5. agent: diagnoses root cause B (often missed in first pass due to B being dependent on A)
6. user: applies fix B
7. user: reruns → error C surfaces
8. [repeat until all issues resolved or root cause pattern emerges]
9. user: may ask agent to "stop and think" or "step back and see the pattern"
10. agent: [ideally] identifies the underlying architectural or design issue that caused multiple cascades

## Example sessions
- Diagnosing and fixing bias job failure with crash recovery and checkpointing (turns 3-12)
- Optimizing Qwen3.6-27B rewriting pipeline with async refactor (turns 13-35)
- Debugging Multi-Rank Training Job Failures (turns 1-18)
- Debugging and fixing data rewriting pipeline validator crash with fallback recovery (turns 3-22)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 1-79)

## When to use
Common in data pipeline debugging, distributed system troubleshooting, and integration work where dependencies between components are complex. Often appears after major refactors or when deploying new infrastructure.

## Friction notes
- **Frustration accumulation:** After 3+ cascades in a session, user tone shifts from patient to demanding; user may say "something bigger is wrong here" or "we're debugging wrong" (sessions 21, 28, 38).
- **Agent exhaustion:** Agent sometimes admits "I don't see the next issue" after fixing several; user may need to guide with "check the logs more carefully" or "trace the data flow" (sessions 24, 38).
- **Preventable cascades:** Some cascades are architectural (inherent to the system design) but others are detection-order problems—agent could have audited all 5 possible failure sites at once instead of discovering them sequentially (sessions 38).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 7/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Cascading Failure Debugging"
