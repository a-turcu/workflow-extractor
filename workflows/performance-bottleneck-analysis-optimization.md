# Pattern: Performance Bottleneck Analysis and Optimization

**Frequency:** 8/39 sessions
**Shape:** Job or operation runs slowly, agent analyzes metrics and identifies performance bottleneck, user requests optimization strategy, agent proposes architectural change (streaming, batching, async, parallelization), user approves refactor.
**Relevant skills:** [skill:brainstorming]
**Friction:** occasional — user sometimes disagrees with analysis ("are you sure that's the bottleneck?") or rejects proposed optimization as too complex.

## Steps
1. user: reports slow operation, OOM, or timeout
2. agent: analyzes metrics (throughput, memory usage, latency breakdown)
3. agent: identifies bottleneck (full-table loads, synchronous loops, high memory allocations, sequential processing)
4. user: asks probing questions ("why is it slow?" or "can we speed it up?")
5. agent: proposes optimization strategy (streaming, batching, async parallelism, row-group processing, off-load to external tool)
6. agent: provides implementation estimate (speedup factor, time savings)
7. user: [optional] validates estimate by checking external references or prior results
8. user: approves refactor strategy
9. agent: implements the optimization
10. user: validates improvement with rerun or benchmark

## Example sessions
- Backfilling token counts in data pipeline with streaming and SLURM hardening (turns 5-13)
- Optimizing Qwen3.6-27B rewriting pipeline with async refactor (turns 1-30)
- Optimizing pipeline checkpointing for performance (turns 1-20)
- Debugging OOM Kill in Data Pipeline Sampling Step (turns 1-8)
- Parallelizing Data Pipeline Tokenization with Job Array Strategy (turns 1-27)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM infrastructure (turns 52-79)

## When to use
When operations hit time or memory constraints on shared infrastructure. Especially common in data pipelines where scale (billions of tokens, millions of rows) makes naive implementations prohibitive.

## Friction notes
- **Incorrect diagnosis:** Agent sometimes misidentifies the bottleneck; user may ask "are you sure?" and request deeper analysis (sessions 14, 38, 52).
- **Optimization complexity:** User sometimes rejects optimization as "overkill" or requesting simpler alternatives; agent needs to justify why the simple approach won't work (sessions 15, 22).
- **Speedup skepticism:** Estimated speedups (8–16×) sometimes seem unrealistic to users; validation with actual jobs required (sessions 10, 22).

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 8/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Performance Bottleneck Analysis and Optimization"
