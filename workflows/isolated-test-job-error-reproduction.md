# Pattern: Isolated Test Job for Error Reproduction

**Frequency:** 3/39 sessions
**Shape:** Error occurs in production job but is hard to debug at scale. User requests isolated smaller test job that reproduces the error, agent sets up test job with subset of data, error is reproduced and debugged, fix is validated on test, then applied to production.
**Relevant skills:** none
**Friction:** none observed — isolating the problem is usually effective and appreciated.

## Steps
1. user: [describes] mysterious error in large-scale job; error is hard to reproduce
2. agent: proposes creating test job with smaller dataset/parameters
3. agent: scaffolds test job script (same code path, subset of data)
4. user: approves test job setup
5. agent: runs test job (faster iteration, easier debugging)
6. user: [observes] error reproduced on test job
7. agent: investigates logs and traces root cause
8. agent: proposes fix based on test investigation
9. user: validates fix on test job
10. agent: applies fix to production code
11. user: reruns production job with fix (or schedules when resources available)

## Example sessions
- Debugging and running LM-Eval benchmarks on fine-tuned model (turns 5-12)
- Debugging Multi-Rank Training Job Failures (turns 22-26, implied pattern)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 63-72)

## When to use
When production-scale jobs (hours or days) make debugging slow. Test jobs compress the feedback loop and allow faster iteration. Particularly valuable for non-deterministic or intermittent errors.

## Friction notes
None observed. Test jobs are universally successful in these sessions.

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 3/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Isolated Test Job for Error Reproduction"
