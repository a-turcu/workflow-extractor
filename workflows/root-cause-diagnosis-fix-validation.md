# Pattern: Root Cause Diagnosis → Fix Implementation → Validation

**Frequency:** 10/39 sessions
**Shape:** Agent diagnoses production issue root cause, user approves fix strategy, implementation is executed, then validation confirms the fix works.
**Relevant skills:** none
**Friction:** occasional — agent sometimes misdiagnoses initially or proposes incomplete fixes; user often asks clarifying questions before approving.

## Steps
1. user: reports production failure, error log, or unexpected behavior
2. agent: investigates logs/code, identifies root cause
3. user: asks clarifying questions or requests alternative approaches (occasional friction)
4. agent: proposes targeted fix with explanation
5. user: approves fix strategy
6. agent: implements the fix (code changes, script updates, config adjustments)
7. user: requests validation by re-running, testing, or submitting job
8. agent: validates fix works (tests pass, job completes, error resolved)

## Example sessions
- Diagnosing and fixing data pipeline preprocessing failure (turns 1-8)
- Debugging and running LM-Eval benchmarks on fine-tuned model (turns 2-12)
- Fixing data pipeline schema mismatches for mixed dataset types (turns 1-6)
- Debugging Multi-Rank Training Job Failures (turns 1-18)
- Debugging and fixing data rewriting pipeline validator crash with fallback recovery (turns 1-22)

## When to use
When a production system fails and requires diagnosis, fix, and validation. Common in data pipelines, training jobs, and infrastructure issues where the failure is deterministic and reproducible.

## Friction notes
- **Misdiagnosis:** Agent sometimes identifies surface cause instead of root cause; user needs to ask "but why did that happen?" to reach the real issue (sessions 21, 38).
- **Incomplete fixes:** Agent proposes a fix that works for one case but doesn't generalize; user requests broader coverage (sessions 6, 24, 28).
- **Re-runs take time:** User sometimes wants to validate immediately but job queues are long; user may ask "will this definitely work?" before rerunning (sessions 12, 38).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 10/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Root Cause Diagnosis → Fix Implementation → Validation"
