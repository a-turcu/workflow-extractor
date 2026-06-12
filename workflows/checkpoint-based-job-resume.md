# Pattern: Checkpoint-Based Job Resume After Interruption

**Frequency:** 8/39 sessions
**Shape:** Job times out, crashes, or is manually stopped. Checkpoint exists. Job is resubmitted or continued, and pipeline resumes from checkpoint without data loss.
**Relevant skills:** none
**Friction:** occasional — user sometimes unsure if checkpoint will be loaded correctly, asks for verification; agent occasionally forgets to account for checkpoint logic in fixes.

## Steps
1. user: [detects] job failed, timed out, or stopped unexpectedly
2. agent: investigates checkpoint location and format
3. agent: confirms checkpoint contains last processed state (index, partial results, etc.)
4. user: asks "will it resume correctly from checkpoint?" or "should I delete the checkpoint?"
5. agent: assures that auto-resume is implemented; job will load checkpoint on resubmit
6. user: resubmits job (same script, same output directory)
7. agent: confirms job is running and observes checkpoint being loaded
8. agent: tracks progress to verify job resumed at correct position (logs show "resumed from index X" or checkpoint timestamp)
9. [optional] user later verifies that output files continued from checkpoint (no duplicate rows, no data loss)

## Example sessions
- Diagnosing and fixing bias job failure with crash recovery and checkpointing (turns 6-12)
- Backfilling token counts in data pipeline with streaming and SLURM hardening (turns 13-20)
- Separated Assembly from Retry in Data Rewriting Pipeline (turns 16-23)
- Debugging and fixing data rewriting pipeline validator crash with fallback recovery (turns 2-8)
- Job Status Investigation and Completion Verification (turns 8-21)
- Fixing OOM in data pipeline merge-split with streaming and leakage resolution (turns 6-12)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 36-50)

## When to use
Standard practice in long-running data pipeline or model training work. Checkpointing is the difference between "start over" and "resume progress" after infrastructure failures.

## Friction notes
- **Checkpoint corruption:** User sometimes asks "is the checkpoint corrupted?" if resume doesn't work as expected; requires investigation (sessions 6, 14, 38).
- **Incomplete checkpoints:** Agent occasionally forgets that checkpoints may contain partial data and resume should skip that partial entry (sessions 24, 28).
- **Resume not configured:** Some jobs don't have checkpoint support; user surprised when job restarts from beginning instead of resuming; agent clarifies which pipeline stages have checkpoint support (sessions 10, 38).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 8/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Checkpoint-Based Job Resume After Interruption"
