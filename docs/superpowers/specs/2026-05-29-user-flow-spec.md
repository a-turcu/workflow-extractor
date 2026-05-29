# Spec: User-Facing Flow — Conversation Pattern Extractor

_Bridges the user's interaction notes into the existing design architecture._

## Context

The [design spec](./2026-05-26-ai-workflow-profiler-design.md) defines four layers (Extraction → Compression → LLM Summarization → Output). This spec defines **how the user experiences those layers** — the interactive flow when the skill is invoked.

## User Flow (Steps 1–5)

### Step 1: Repo Selection — "Which conversations should I look through?"

The user is asked which repositories/projects to include in the analysis.

**Data available (session store):**

| project_dir | sessions | branches |
|---|---|---|
| rl-finetuning | 56 | main, feature/data-processing, sft-data, demo-data-processing |
| red-teaming | ~15 | main, inspectai, bias-llm-judge |
| rewriting | ~8 | experiment/data-rewriting |
| instruction-finetuning | ~5 | main |
| ms-swift | ~5 | feature/improvements |
| app-ft | ~3 | results-app |
| skill | ~2 | (none) |
| (home dir / misc) | ~10 | — |

**UX:** Present a multi-select list grouped by project with session counts. Default: all projects selected. Allow filtering by date range.

```
Which projects should I analyze?

  [x] rl-finetuning (56 sessions, 4 branches)
  [x] red-teaming (15 sessions, 3 branches)
  [x] rewriting (8 sessions)
  [x] instruction-finetuning (5 sessions)
  [ ] ms-swift (5 sessions)
  [ ] app-ft (3 sessions)
  [ ] skill (2 sessions)

Date range: [all time] / [last 2 weeks] / [last month] / [custom]
```

**Maps to architecture:** Determines which `session_id`s feed into the Extraction Layer queries.

---

### Step 2: Toolkit Discovery — "What tools/agents/skills are available?"

Before analysis, the tool inventories the installed toolkit to know what's possible vs. what's actually used.

**Data sources:**
- Filesystem: `~/.agents/skills/` and `~/.codex/superpowers/skills/` for installed skills
- System prompt parsing: available agents listed in the tool's own invocation context
- Session store: grep for actual invocations (skill names, agent_type patterns)

**Output (internal, feeds into profile):**

```json
{
  "installed_skills": ["brainstorming", "writing-plans", "systematic-debugging", "test-driven-development", "using-superpowers", "..."],
  "installed_agents": ["software-engineer", "data-engineer", "data-scientist", "documentation-writer", "software-architect", "testing-engineer", "ui-ux-expert"],
  "builtin_agents": ["explore", "task", "general-purpose", "rubber-duck", "code-review", "research", "security-review"],
  "skills_observed_in_sessions": ["brainstorming", "using-superpowers"],
  "agents_observed_in_sessions": ["software-engineer", "explore"],
  "adoption_rate": "3/14 skills used, 2/7 custom agents used"
}
```

**UX:** Not interactive — runs silently as part of extraction. Results surface in the profile under "My Toolkit."

---

### Step 3: Conversation Classification — "What did you do?"

Each session is classified by task type. This is the core analytical step.

**Classification taxonomy:**

| Type | Signal heuristics | LLM confirmation |
|---|---|---|
| **Feature development** | Files created, long first messages, branch name contains `feature/` | ✓ |
| **Bug fix / Debugging** | Error logs in user messages, branch has `fix/` or `bug/`, checkpoint mentions "debug" | ✓ |
| **Information / Exploration** | No files edited, no commits, short sessions, questions in user messages | ✓ |
| **Refactoring** | Files edited but not created, same project across sessions | ✓ |
| **Setup / Configuration** | `.yaml`, `.toml`, `.env` files dominant, short sessions | ✓ |
| **Documentation** | `.md` files dominant, docs-related branch names | ✓ |
| **Code review** | PR refs, review-related keywords | ✓ |
| **Data work** | Data-related branch names, large file operations, data-engineer agent used | ✓ |

**Two-pass approach:**
1. **Heuristic pre-classification** (structured extraction, no LLM) — assigns a confidence score
2. **LLM confirmation** (summarization layer) — validates/overrides with natural language understanding

---

### Step 4: Conversation Summary — "How did you solve it?"

Per-session summary capturing both *what* was done and *how* the human-AI collaboration worked.

#### 4a. Tools/Agents/Skills Used

Extracted from assistant responses via pattern matching:

```python
per_session_tooling = {
  "session_id": "...",
  "skills_invoked": ["brainstorming"],
  "agents_delegated_to": ["software-engineer", "explore"],
  "tool_calls_distribution": {
    "edit": 12,
    "view": 34,
    "grep": 8,
    "bash": 15,
    "create": 3,
    "task": 4
  },
  "delegation_depth": "high"  # how much work went to sub-agents vs direct
}
```

#### 4b. User Interaction Style (NEW — not in original design)

Captures *how* the user communicates with the AI. Detected from turn patterns:

| Signal | Detection method |
|---|---|
| **Specification-first** | First user message >300 chars, structured/numbered requirements |
| **Iterative/corrective** | Short messages after long assistant responses, negation words ("no", "instead", "not that") |
| **Paste-heavy** | User messages contain code blocks, error logs, config snippets (detect via ``` markers, traceback patterns) |
| **Interrupt/redirect** | Topic shift mid-conversation, "actually", "wait", "forget that" |
| **Compact/reset** | Session has unusually few turns for its duration (suggests /compact usage) |
| **Delegator** | Very short instructions, high agent delegation count |
| **Hands-on co-pilot** | Many edits, low delegation, user provides code alongside instructions |

**Per-session output:**

```json
{
  "interaction_signals": {
    "first_msg_length": 847,
    "avg_user_msg_length": 142,
    "corrections_count": 2,
    "pastes_detected": 3,
    "redirects_detected": 1,
    "style_label": "specification-first with mid-course corrections"
  }
}
```

**Aggregated across sessions → collaboration style profile:**

```markdown
## Your Collaboration Style

You're a **specification-first developer** — your opening messages average 400+ characters
with structured requirements. You paste error logs and code snippets frequently (68% of
debugging sessions). You redirect the AI about once every 4 sessions, typically with
architectural corrections ("use X approach instead") rather than cosmetic ones.
```

---

### Step 5: Structured Output — "Share with others"

Final output is a shareable artifact combining all of the above.

**Output formats:**

| Format | Use case | Content |
|---|---|---|
| **Full profile** (markdown) | Share on GitHub, internal wiki | Complete workflow fingerprint |
| **TIL snippets** (short text) | Slack/Teams posts | 2-3 sentence insights |
| **Weekly digest** (markdown) | Standup prep | What changed this week |
| **Template extract** (yaml/json) | Workflow templates for others | Reusable workflow patterns |

**New addition — Workflow Templates:**

When a recurring pattern is detected (e.g., "always uses brainstorming → plan → implement → review"), extract it as a shareable template:

```yaml
# workflow-template: feature-development.yaml
name: "Specification-First Feature Development"
author: "[anonymized]"
extracted_from: 12 sessions
steps:
  - phase: requirements
    action: "Write detailed spec with numbered requirements"
    skill: brainstorming
    typical_duration: "5-10 min"
  - phase: planning
    action: "Generate implementation plan"
    skill: writing-plans
  - phase: implementation
    action: "Delegate to software-engineer agent"
    agent: software-engineer
  - phase: validation
    action: "Run tests and verify"
    agent: testing-engineer
success_indicators:
  - "Fewer mid-session redirects (avg 0.3 vs 1.2 without this workflow)"
  - "Higher commit rate per session"
```

These templates are the "share with others" artifact — colleagues can adopt them as starting points for their own AI workflows.

---

## Data Availability Assessment

Based on the actual session store (107 sessions, 494 turns):

| Step | Data source | Available? | Gaps |
|---|---|---|---|
| 1. Repo selection | `sessions.cwd`, `sessions.branch` | ✅ Full | None |
| 2. Toolkit inventory | Filesystem + session text search | ✅ Full | Need to scan skill directories |
| 3. Classification | Turns, checkpoints, file ops, refs | ✅ Full | LLM needed for ambiguous cases |
| 4a. Tools used | Assistant response text patterns | ⚠️ Partial | Tool calls aren't structured in DB — must parse from response text |
| 4b. User interaction style | `turns.user_message` text analysis | ✅ Full | Compact/interrupt detection is heuristic |
| 5. Output generation | All above + LLM | ✅ Full | None |

**Key gap:** The session store records turns as flat text (user_message, assistant_response). Tool calls, skill invocations, and agent delegations are embedded in the assistant_response text and must be extracted via regex/heuristics. This is workable but lossy.

---

## Implementation Priority

| Priority | Component | Effort | Value |
|---|---|---|---|
| P0 | Step 1: Repo selection (SQL queries) | Low | Enables scoping |
| P0 | Step 3: Classification heuristics | Medium | Core value prop |
| P0 | Step 5: Profile markdown output | Low | Tangible deliverable |
| P1 | Step 2: Toolkit inventory | Low | Enriches profile |
| P1 | Step 4a: Tool/agent extraction | Medium | Pattern detection |
| P1 | Step 4b: Interaction style analysis | Medium | Differentiator (novel) |
| P2 | Step 5: Workflow templates | High | Sharing mechanism |
| P2 | Step 5: Weekly digests | Medium | Ongoing value |

---

## Relationship to Mission Statement

| Mission goal | This spec addresses it via |
|---|---|
| "Extract and describe workflows" | Steps 3–4: classify + summarize each conversation |
| "Developers can reflect" | Step 5: full profile with patterns |
| "Share with colleagues for mutual learning" | Step 5: TIL snippets + workflow templates |
| "No scoring, no ranking" | Purely descriptive — style labels, not scores |
| "Track evolution over time" | Time-series in profile + weekly digests |
| "Peer learning through transparency" | Workflow templates others can adopt |

The user's notes (steps 1–5) map 1:1 onto the mission's goals. Step 4b (interaction style analysis) is a **novel contribution** beyond the original mission — it captures not just *what* you do but *how you communicate* with the AI, which is arguably the most interesting thing to share with others.
