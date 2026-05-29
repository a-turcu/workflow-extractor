# Recurring Interaction Patterns from Session Skeletons

## Pattern: Job Failure → Root Cause Diagnosis → Fix Implementation

**Frequency:** 12/33 sessions
**Shape:** User reports a job/script failure; agent diagnoses root cause from logs/error; user confirms; agent implements fix and validates.
**Relevant skills:** none

### Steps
1. user: Reports job failure or unexpected behavior (e.g., "job crashed", "script failed", "error on line X")
2. agent: Investigates logs, reproduces issue, or analyzes code to diagnose root cause
3. agent: Explains the root cause with technical detail (e.g., "KeyError from missing column", "OOM because of full DataFrame load")
4. user: Confirms understanding or requests fix
5. agent: Implements targeted fix, runs tests, and validates (e.g., "all N tests pass")

### Example sessions
- Debugging and running LM-Eval benchmarks on fine-tuned model (turns 1-12)
- Diagnosing and fixing data pipeline preprocessing failure (turns 1-4)
- Debugging OOM Kill in Data Pipeline Sampling Step (turns 1-4)
- Debugging Multi-Rank Training Job Failures (turns 1-17)
- Fixing data pipeline schema mismatches (turns 1-5)
- Debugging and fixing data rewriting pipeline validator crash (turns 1-8)
- Debugging and fixing type errors in data pipeline retry mechanism (turns 1-8)
- Fixing OOM in data pipeline merge-split (turns 1-7)

### When to use
Use this pattern when a production job or script fails unexpectedly and needs rapid diagnosis and remediation. The agent's systematic approach (investigate → diagnose → fix → test) minimizes back-and-forth.

---

## Pattern: Clarifying Architecture → Explaining Pipeline Design

**Frequency:** 9/33 sessions
**Shape:** User asks about how a system is structured or designed; agent explains the architecture, data flow, or decision rationale; user may ask follow-up questions to deepen understanding.
**Relevant skills:** none

### Steps
1. user: Asks how a system works, why it was designed a certain way, or what a specific component does (e.g., "how do retries work?", "what does this step do?")
2. agent: Explains the architecture or design with detail (e.g., "pipeline has 3 stages, each with checkpointing")
3. user: (optional) Asks clarifying follow-up questions about specific aspects
4. agent: Elaborates on particular aspects or shows examples

### Example sessions
- Refining rewriting pipeline prompts with task-specific rubric integration (turns 1-12)
- Diagnosing and fixing data pipeline preprocessing failure (turns 3-8)
- Optimizing pipeline checkpointing for performance (turns 1-4)
- Job Status Investigation and Completion Verification (turns 1-20)
- Adding reasoning tokens and chat template to instruction-finetuned model (turns 1-10)
- Debugging and fixing data rewriting pipeline validator crash (turns 3-6)
- Diagnosing and fixing data rewriting pipeline completion validation (turns 1-10)

### When to use
Use when team members need to understand how existing systems work before making changes. Reduces repeated explanations and builds shared mental models.

---

## Pattern: Configuration/Setup → Initialization → Status Check

**Frequency:** 8/33 sessions
**Shape:** User sets up a new component (config, script, model) or initializes a system; agent validates or executes setup; user checks status or confirms readiness.
**Relevant skills:** none

### Steps
1. user: Requests setup, initialization, or configuration (e.g., "/init", "create job file", "download model")
2. agent: Executes setup, creates files, or confirms configuration (provides paths, versions, or status)
3. user: (optional) Requests status check or validation
4. agent: Confirms readiness, reports success, or flags issues

### Example sessions
- Submitting and monitoring parallel AIR-Bench benchmark jobs (turns 1-2, then 11-12)
- Building a Config-Driven Data Pipeline for SFT Training Phase (turns 1-2)
- Backfilling token counts in data pipeline (turns 1-5)
- Exploring Inspect AI for LLM Adversarial Testing (turns 1-2)
- Replacing starcoder2 dataset with starcoderdata via HF streaming (turns 1-7)
- Parallelizing Data Pipeline Tokenization (turns 1-3)

### When to use
Use for reproducible setup workflows where initialization state must be validated before proceeding. Common in CI/CD, data pipeline, and model preparation tasks.

---

## Pattern: Multiple Failures Cascading → Iterative Fix Cycle

**Frequency:** 7/33 sessions
**Shape:** Initial fix doesn't fully resolve the issue; user retests; additional failure modes surface; agent fixes each in sequence; cycle repeats until success.
**Relevant skills:** none

### Steps
1. user: Requests fix for first issue
2. agent: Implements fix, tests pass initially
3. user: Reruns in full context; new failure surfaces
4. agent: Diagnoses new root cause (often related to first but in different component)
5. user: Confirms fix and reruns
6. (cycle repeats until all failures resolved)

### Example sessions
- Debugging Multi-Rank Training Job Failures (turns 5-17)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM (turns 10-40, multiple crashes and fixes)
- Consolidating divergent data pipeline workstreams (turns 26-34)
- Fixing OOM in data pipeline merge-split (turns 5-18)
- Debugging and fixing data rewriting pipeline validator crash (turns 7-21)

### When to use
Use when fixing one issue unmasks deeper problems (e.g., environment drift, cascading dependencies, masked errors). Expect iterations and build in checkpointing/validation at each step.

---

## Pattern: User Proposes Change → Agent Implements → Tests Pass → Commit/Push

**Frequency:** 9/33 sessions
**Shape:** User requests a code or configuration change; agent implements it; tests are run and pass; user requests commit/push; agent executes or notes issues.
**Relevant skills:** none

### Steps
1. user: Requests a specific code or configuration change (e.g., "remove this field", "add logging", "update this value")
2. agent: Implements the change with explanation
3. agent: Runs test suite; reports pass/fail count (e.g., "all 194 tests pass")
4. user: Requests commit or push
5. agent: Commits and pushes (or notes auth/conflicts if present)

### Example sessions
- Optimizing pipeline checkpointing for performance (turns 5-14)
- Consolidated divergent data pipeline workstreams (turns 11-24)
- Debugging and fixing data rewriting pipeline validator crash (turns 11-25)
- Splitting rewriting pipeline work into logical commits (turns 1-6)
- Upgrading Sample Quality Detection with Targeted Correction Prompts (turns 8-24)
- Adding reasoning tokens and chat template to instruction-finetuned model (turns 32-40)

### When to use
Use for straightforward code/config changes where implementation → test → version control is the expected flow. Minimizes context switching.

---

## Pattern: Feature Analysis → Design Exploration → Implementation Decision

**Frequency:** 6/33 sessions
**Shape:** User presents a problem or feature requirement; agent (optionally with brainstorming skill) explores multiple approaches; user chooses one; agent prepares or implements solution.
**Relevant skills:** [skill:brainstorming], [skill:writing-plans]

### Steps
1. user: Presents feature requirement or design problem (e.g., "how do we parallelize this?", "compare two approaches")
2. agent (or brainstorming skill): Analyzes options, lists trade-offs, recommends approach
3. user: Chooses preferred approach or asks clarifying questions
4. agent: Confirms choice; prepares implementation plan or begins implementation

### Example sessions
- Building a Config-Driven Data Pipeline for SFT Training Phase (turns 2-5)
- Debugging and refactoring data sampling to respect PRISM token budgets (turns 13-19)
- Parallelizing Data Pipeline Tokenization (turns 2-14)
- Separated Assembly from Retry in Data Rewriting Pipeline (turns 7-11)
- Fixing OOM in data pipeline merge-split (turns 1-4)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM (turns 54-58)

### When to use
Use early in feature work or when multiple valid approaches exist. Brainstorming skill helps explore design space faster; writing-plans captures decisions for later reference.

---

## Pattern: Research/Lookup → Report with Examples → Iterative Refinement

**Frequency:** 5/33 sessions
**Shape:** User asks agent to research or look up information; agent gathers data and produces a report/document; user requests refinements; agent updates with iterations.
**Relevant skills:** none

### Steps
1. user: Requests research, lookup, or investigation (e.g., "find models that use think tags", "check if X exists")
2. agent: Gathers information and produces report/document (markdown, table, structured output)
3. user: Reviews and requests refinement (e.g., "filter to only X", "add Y details", "reformat Z")
4. agent: Applies refinement and updates document
5. (cycle repeats for each refinement request)

### Example sessions
- Adding reasoning tokens and chat template to instruction-finetuned model (turns 5-32)
- Exploring Inspect AI for LLM Adversarial Testing (turns 3-7)
- Designing dual-method bias evaluation framework (turns 1-4)
- Creating presentation slides for synthetic data experiment (turns 1-7)

### When to use
Use for research-heavy tasks where understanding landscape and options is the goal. Documents serve as reference; iterations refine until satisfaction.

---

## Pattern: Job Submission → Monitoring → Completion Check

**Frequency:** 8/33 sessions
**Shape:** User requests SLURM job submission or script execution; agent submits job with ID; user monitors progress; agent reports status, ETA, or completion.
**Relevant skills:** none

### Steps
1. user: Requests job submission (sbatch), script execution, or download/processing run
2. agent: Submits job (provides job ID) or executes command with expected duration
3. user: Asks for status, progress, or completion check (either immediately or later)
4. agent: Reports job status, progress percentage, ETA, completion, or failure

### Example sessions
- Submitting and monitoring parallel AIR-Bench benchmark jobs (turns 3-12)
- Backfilling token counts in data pipeline (turns 5-17)
- Optimizing Qwen3.6-27B rewriting pipeline with async refactor (turns 11-35)
- Parallelizing Data Pipeline Tokenization (turns 21-27)
- Consolidating divergent data pipeline workstreams (turns 16-24)
- Job Status Investigation and Completion Verification (turns 1-20)
- Replacing starcoder2 dataset with starcoderdata via HF streaming (turns 4-22)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM (turns 5-79)

### When to use
Use for any long-running background task (SLURM job, download, large computation). Provides visibility without blocking user workflow.

---

## Pattern: Schema/Column Mismatch → Detection → Fix with Fallback

**Frequency:** 4/33 sessions
**Shape:** Pipeline fails because data schema doesn't match expectations; agent identifies column mismatch; user requests fix to handle both schemas; agent implements schema detection and fallback logic.
**Relevant skills:** none

### Steps
1. user: Reports pipeline failure on specific dataset (e.g., "KeyError: 'messages'")
2. agent: Diagnoses root cause—column name or schema varies across datasets
3. agent: Proposes fix—detect schema at runtime and handle variants (e.g., use 'text' if 'messages' missing)
4. agent: Implements fix with fallback logic; adds tests
5. user: Confirms all variants now work

### Example sessions
- Diagnosing and fixing data pipeline preprocessing failure (turns 1-4)
- Fixing data pipeline schema mismatches (turns 1-6)
- Debugging and fixing data rewriting pipeline validator crash (turns 5-8)
- Debugging and optimizing large-scale model rewriting pipeline with vLLM (turns 46-47)

### When to use
Use for heterogeneous data pipelines that ingest datasets from multiple sources with inconsistent schemas. Reduces need for data standardization upfront.

---

## Pattern: Skill Invocation for Design/Planning

**Frequency:** 4/33 sessions
**Shape:** User invokes a superpowers skill ([skill:brainstorming], [skill:writing-plans], [skill:subagent-driven-development]) to assist with analysis, planning, or execution; skill provides structured output; user decides on next step.
**Relevant skills:** [skill:brainstorming], [skill:writing-plans], [skill:subagent-driven-development], [skill:using-superpowers]

### Steps
1. user: Invokes skill explicitly (e.g., "brainstorm", "write plan", "use subagents to execute")
2. skill: Provides structured analysis, design options, or execution plan
3. user: Reviews output and either approves, refines, or decides next action
4. agent (or skill): Proceeds with approved plan or revised approach

### Example sessions
- Separated Assembly from Retry in Data Rewriting Pipeline (turns 8-12)
- Parallelizing Data Pipeline Tokenization (turns 11-14)
- Learning superpowers skill system (turns 1-4)
- Architecting SFT-Phase Config-Driven Data Pipeline (turns 1-2)

### When to use
Use when facing design decisions, large refactors, or complex multi-step execution plans. Skills provide structure and handle complexity.

---

## Pattern: Quick Permission/Cleanup Fix with Minimal Interaction

**Frequency:** 3/33 sessions
**Shape:** User requests a simple file/permission operation or cleanup; agent executes in one step; user confirms success or asks follow-up.
**Relevant skills:** none

### Steps
1. user: Requests permission change, file deletion, or cleanup (e.g., "chmod", "rm", "update .gitignore")
2. agent: Executes command and confirms result
3. user: (optional) Requests variant or follow-up (e.g., "do the same for subdirectories")
4. agent: Executes follow-up

### Example sessions
- Gitignore cleanup and conversation history discovery (turns 1-2)
- Configuring Group Access to Red Team Project Directory (turns 1-8)
- Installing Superpowers extension and troubleshooting Copilot CLI compatibility (turns 6-8)

### When to use
Use for low-risk, high-confidence operations (file cleanup, permission fixes). Minimal discussion needed if command is straightforward.

