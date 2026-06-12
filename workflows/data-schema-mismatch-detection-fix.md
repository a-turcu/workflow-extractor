# Pattern: Data Schema Mismatch Detection and Fix

**Frequency:** 4/39 sessions
**Shape:** Pipeline fails because datasets have inconsistent column names or formats. Agent detects mismatch by examining error or sample data, proposes schema-aware fix, implements detection logic in pipeline, then tests on affected datasets.
**Relevant skills:** none
**Friction:** none observed — issues are structural and fixes are straightforward.

## Steps
1. user: [reports] pipeline step failed on a subset of datasets
2. agent: examines error message or sample data
3. agent: identifies root cause — different datasets have different column structures (e.g., one has `messages`, another has `text`, another has `content`)
4. agent: proposes schema detection logic to handle multiple formats
5. user: asks clarifying questions about which datasets use which format
6. agent: audits dataset schema across all datasets and documents the variations
7. agent: implements schema detection in pipeline step (check for X column, fallback to Y, etc.)
8. user: requests fix be applied to all affected datasets
9. agent: updates detection logic to be comprehensive
10. user: reruns pipeline on affected datasets to validate
11. agent: confirms pipeline handles all schema variants

## Example sessions
- Diagnosing and fixing data pipeline preprocessing failure (turns 1-8)
- Fixing data pipeline schema mismatches for mixed dataset types (turns 1-6)
- Debugging and fixing data rewriting pipeline validator crash with fallback recovery (turns 5-8)
- Debugging OOM Kill in Data Pipeline Sampling Step (turns 1-8, related)

## When to use
When integrating multiple datasets from different sources or building pipelines that need to handle heterogeneous data formats. Common in data processing work where data standardization is incomplete.

## Friction notes
None observed. Detection and fixes are logical and deterministic.

---

## Skill Candidate

**Status:** ✅ Candidate
**Reasoning:** 4/39 sessions, no local or ecosystem skill found
**To generate a skill:** tell the agent "generate skill from Data Schema Mismatch Detection and Fix"
