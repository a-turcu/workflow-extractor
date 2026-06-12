---
name: root-cause-diagnosis-fix-validation
description: Use when a production job, data pipeline, training run, or infrastructure workflow fails reproducibly and the user needs root-cause diagnosis before approving a fix or rerunning an expensive job.
---

# Root Cause Diagnosis, Fix, and Validation

## Overview

Use this when a failure is real, reproducible, and costly to rerun. The goal is not a plausible patch; it is an evidence-backed root cause, a fix the user explicitly approves, and the cheapest convincing validation before another run.

## When to Use

```dot
digraph when_to_use {
    rankdir=LR;
    "Production failure or deterministic job error?" [shape=diamond];
    "Need proven cause before code changes or rerun?" [shape=diamond];
    "Use this skill" [shape=box];
    "Use ordinary implementation workflow" [shape=box];

    "Production failure or deterministic job error?" -> "Need proven cause before code changes or rerun?" [label="yes"];
    "Production failure or deterministic job error?" -> "Use ordinary implementation workflow" [label="no"];
    "Need proven cause before code changes or rerun?" -> "Use this skill" [label="yes"];
    "Need proven cause before code changes or rerun?" -> "Use ordinary implementation workflow" [label="no"];
}
```

- Failed SLURM jobs, stuck training runs, pipeline crashes, validator failures, import/config regressions, NCCL/vLLM/service crashes
- Expensive reruns where the user asks what happened, why it happened, or whether a resubmission will fail again
- Multi-stage systems with checkpoints, retries, fallbacks, assembly/finalization, or resume behavior

**Do not use for:**
- speculative hardening without failure evidence
- incidents you cannot yet reproduce or bound; gather observability first

## Quick Reference

| Phase | Required output | Hard gate |
|-------|-----------------|-----------|
| Diagnose | Failing step, upstream trigger, evidence, ruled-out alternatives | No fix proposal before evidence |
| Propose | Targeted fix, affected paths, remaining risks, cheapest validation | No edits before approval |
| Implement | Surgical change, regression coverage or reproduction check | No unrelated refactors |
| Validate | Fresh proof, then rerun and monitoring plan if needed | No "fixed" claim without evidence |

## Implementation

1. **Pin the failure precisely.** Capture job ID, stage, timestamp, exact error text, last successful checkpoint or artifact, and whether resume is possible.

2. **Prove root cause, not surface symptom.** Trace backward from the crash to the first upstream condition that makes the failure inevitable. For each hypothesis, record evidence, one plausible alternative, and why that alternative is weaker. If the user asks "but why did that happen?", keep tracing.

3. **Check generality before proposing a fix.** Ask whether the same root cause also affects retries, fallback paths, assembly, resume logic, sibling stages, or malformed-input handling. Do not stop at the first case that looks fixed.

4. **Propose the fix before editing.** Explain the exact change, why it addresses the root cause, what it will not solve, and the cheapest validation path. Give alternatives only when they are materially different.

5. **Wait for explicit approval, then implement surgically.** Prefer minimal code, script, or config changes. Add regression coverage when the repo has a natural test path; otherwise add the smallest reproducible check already supported by the codebase.

6. **Validate in layers before expensive reruns.** Prefer the cheapest convincing proof first: unit or integration tests, local script reproduction, static count sanity checks, dry-runs, or resume-path checks. Only then suggest `sbatch` or job resubmission. If queues are long, state confidence and residual risk explicitly instead of promising certainty.

7. **If rerun happens, monitor the old failure point.** Provide the exact commands, logs, or checkpoints that will prove the prior failure no longer occurs and that downstream progress continues.

## Common Mistakes

| Mistake | What goes wrong | Correction |
|---------|-----------------|------------|
| Misdiagnosing the last exception | Fixes the crash site while the upstream bad state remains | Trace to the earliest corrupted input, env boundary, or crashed dependency |
| Shipping a one-path fix | Validator passes, but retries, fallback assembly, or resume still fail | Enumerate every sink that consumes the bad state and cover them all |
| Telling the user to rerun too early | Long queues hide that nothing was actually proven | Do layered local validation first |
| Overpromising | "This will definitely work" creates false confidence | State evidence, confidence level, and remaining risk separately |

## Real-World Impact

Applied correctly, this pattern has resolved failures such as broken import paths in evaluation jobs, malformed pipeline records that needed normalization plus fallback behavior, and crashed model-serving jobs that required checkpoint-aware recovery before safe resume.
