# Pattern: Job Submission and Monitoring Loop

**Frequency:** 7/39 sessions
**Shape:** User orchestrates job submissions (SLURM/GPU), then repeatedly polls for status, progress metrics, and completion signals.
**Relevant skills:** none
**Friction:** none observed — monitoring is straightforward, though sometimes user becomes impatient with slow progress and requests optimization.

## Steps
1. user: submits job via sbatch or command with specific parameters
2. agent: confirms submission (job ID, queue status)
3. user: asks for status (progress, runtime, ETA)
4. agent: reports metrics (throughput, % complete, time remaining, resource utilization)
5. user: [optional] requests optimization or course correction based on metrics
6. agent: [optional] adjusts parameters (concurrency, time limits, model parameters)
7. user: repeats polling until job completes or fails
8. agent: reports final status (success/failure, output location, next steps)

## Example sessions
- Submitting and monitoring parallel AIR-Bench benchmark jobs (turns 1-12)
- Diagnosing and fixing bias job failure with crash recovery and checkpointing (turns 5-12)
- Job Status Investigation and Completion Verification (turns 1-21)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 26-71)

## When to use
When running long-lived jobs on shared infrastructure (SLURM clusters, cloud GPUs). Typical durations: hours to days. User needs real-time visibility into progress because long queues and resource constraints make failure modes uncertain.

## Friction notes
None observed in the sessions. The interaction is goal-oriented and predictable. Occasional impatience when jobs run slower than expected (sessions 25, 38).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 7/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Job Submission and Monitoring Loop"
