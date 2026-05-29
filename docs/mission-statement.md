# Mission Statement: AI Workflow Extractor

## The Problem

Developers are adopting agentic AI coding tools at unprecedented pace — GitHub Copilot CLI, Claude Code, Cursor, and others. A growing community shares how they work with AI through blog posts, SKILL.md files, and cursorrules repos. But all of this sharing is **manually authored** — developers write about their workflows after the fact, from memory, losing detail and nuance.

Meanwhile, every AI coding session already records exactly what happened: which skills were invoked, which agents were delegated to, how the developer steered the conversation, and what was produced. This data exists but goes unused.

**The gap:** There is no tool that automatically extracts workflow patterns from how developers actually use AI coding agents and produces shareable artifacts from them.

## Our Position

We reject the scoring/ranking paradigm (leaderboards, proficiency assessments, competitive metrics). We also reject the pure analytics paradigm (org-level dashboards measuring adoption rates).

Instead, we focus on **workflow patterns as the unit of knowledge transfer between developers.** A workflow is a recurring sequence of skills, agents, and interaction steps that a developer uses to accomplish a type of task. These patterns are valuable because they show not just *what tools exist* but *how practitioners actually combine them in practice.*

The goal is: **"Here's a workflow that works for this type of task — extracted from real usage, not hypothetical documentation."**

## What We're Building

An extraction tool (Copilot CLI skill) that:

1. **Reads conversation history** — analyzes the session store (past sessions, turns, skill invocations, agent delegations, file operations, commits) to fingerprint each session.

2. **Detects recurring patterns** — clusters sessions by skill/agent combination, identifies workflows that appear 3+ times, and uses LLM synthesis to name and describe them.

3. **Produces workflow cards** (one `.md` file per pattern) containing:
   - **When to use** — what type of task this workflow suits
   - **Step sequence** — what the user does, what skills/agents handle each step, including interaction patterns (corrections, explorations, pivots)
   - **Skills & agents used** — the specific tools involved
   - **Usage stats** — factual data only (session count, projects, avg turns, commits produced)

The atomic unit is the **workflow**, not the developer profile. Workflows are composable, discoverable, and directly actionable by others.

## What We Are NOT

- **Not a leaderboard.** No scores, no rankings, no competition.
- **Not an assessment.** We don't judge quality — we describe observed patterns.
- **Not surveillance.** Opt-in, individual-first. The developer decides what to publish.
- **Not organizational analytics.** Not a management dashboard.
- **Not a skill catalog.** SkillsMP and skills.sh already index skill definitions. We show how skills are *used in combination* in practice.

## The Sharing Model

The extraction tool produces local `.md` files. The developer reviews them, annotates what worked ("this is great for greenfield features, less so for legacy refactoring"), and decides which to publish.

Future: a community platform aggregating published workflows — searchable by task type, skill combination, or domain. Think recipe site, not social network. The value is in the **aggregation** — seeing how 100 developers approach "feature development" with different skill/agent combinations.

## Key Design Decisions

1. **Workflow-centric, not person-centric.** The atomic unit is a workflow pattern, not a developer profile. Profiles can be assembled from workflows later.
2. **Auto-extract, human-curate.** The tool surfaces candidates; the developer approves, rejects, or annotates.
3. **All user messages matter.** Not just the first message — the full interaction history (corrections, pivots, explorations) reveals *how* the developer collaborates with AI.
4. **Factual stats only.** No quality judgments, no "outcome signals." We report what happened (sessions, commits, turns) without claiming it was good or bad.
5. **LLM-assisted detection.** Heuristics find candidate clusters; LLM names and describes the patterns in human-readable form.

## Deferred to Later Versions

- Growth-over-time tracking (how workflows evolve)
- Self-reflection / personal profile page
- TIL snippets and periodic reports  
- Multi-agent support (Claude Code, Cursor session data)
- Privacy/anonymization controls
- Community platform and aggregation
- "No skills/agents" session analysis (direct coding patterns)

## What We Are NOT

- **Not a leaderboard.** No scores, no rankings, no competition. This is a mirror, not a scoreboard.
- **Not an assessment.** We don't test proficiency or certify skills. We describe observed behavior.
- **Not surveillance.** This is opt-in, individual-first. The developer owns their profile and decides what to share.
- **Not organizational analytics.** We're not building a management dashboard. We're building a developer self-reflection tool that happens to be shareable.

## The Social/Educational Angle

The sharing aspect is educational, not competitive. The vision:

- A developer discovers a powerful workflow pattern (e.g., "I use brainstorming → rubber-duck → TDD for every feature") and their profile makes this visible
- A colleague sees the profile and thinks "I never use rubber-duck validation — maybe I should try that"
- Teams organically learn from each other's AI workflows without anyone prescribing "best practices"

This is peer learning through transparency, not top-down standardization.

## Open Questions

Building this tool raises hard design questions we haven't fully resolved:

- **What constitutes a "workflow pattern"?** How do we go from raw session data (tool calls, turns, file edits) to meaningful abstractions like "uses TDD loop" or "delegates complex tasks to sub-agents"?
- **How granular should the profile be?** Too detailed and it's noise; too abstract and it's useless.
- **How do we handle privacy?** Session data contains code, file paths, project names. The profile must abstract away sensitive details while preserving useful workflow information.
- **What's the right update cadence?** Real-time feels invasive; monthly feels stale. Weekly snapshots?
- **How do we detect "growth" vs. "change"?** If usage patterns shift, is that improvement or just different project demands?
- **What makes a good shareable snippet?** How do we auto-generate insights that are genuinely interesting to colleagues vs. trivial observations?

## Starting Point

We begin with the **GitHub Copilot CLI session store** — a SQLite database that already records:
- Sessions (id, cwd, repository, branch, summary, timestamps)
- Turns (user messages, assistant responses, timestamps)
- Checkpoints (titles, overviews, work done, technical details, next steps)
- File operations (file paths, tool used — edit/create, turn index)
- References (commits, PRs, issues linked to sessions)
- Full-text search index across all content

This is rich enough to extract meaningful patterns without requiring any new instrumentation.

## Landscape Analysis

| Tool | What it does | How we differ |
|------|-------------|---------------|
| **GitHub Copilot Metrics Viewer** | Org-level adoption metrics (acceptance rates, active users, suggestions/day) | We're individual-first, workflow-focused, not completion-metrics |
| **BlamePrompt** | Line-level AI attribution, developer score, leaderboard, badges | We don't score or rank; we describe and share workflows |
| **AISA** | AI proficiency assessment via 25-min conversations, scoring across 11 criteria | We don't assess; we observe actual usage patterns passively |
| **WakaTime** | Coding time tracking per language/project/editor | We track AI interaction patterns, not time-in-editor |
| **DevEx/DX platforms** | Survey-based developer experience measurement | We use actual behavioral data, not self-reporting |

## Summary

We're building a **workflow extraction and sharing tool** — a way for developers to understand how they use agentic AI, watch that usage evolve over time, and share their patterns with colleagues for mutual learning. No scores, no rankings, no assessments. Just a clear description of "here's how I work with AI" that others can learn from.
