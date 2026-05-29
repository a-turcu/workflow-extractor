# Spec-Driven Design and Planning

## When to use
When starting a new tool, feature, or system from scratch where requirements need to be clarified, approaches compared, and an implementation plan written before any code. Typically triggered by a high-level idea or goal that needs to be refined into actionable steps.

## Workflow steps
1. **User states high-level goal** — Brief description of what they want to build, often with rough notes or bullet points
2. **Brainstorming skill invoked** — Explores the problem space, asks clarifying questions one at a time
3. **User answers design questions** — Makes choices about scope, approach, tradeoffs (often brief: "yes", "option 3", "don't worry about this yet")
4. **Design spec produced** — Written to docs/ as a structured markdown document
5. **Writing-plans skill invoked** — Converts the design into a step-by-step implementation plan with TDD, file paths, and commit points
6. **Plan reviewed and execution begins** — User approves plan, implementation starts (via subagents or inline)

## Skills & agents used
- Skills: `brainstorming`, `writing-plans`
- Agents: (none during planning; `software-engineer` during execution)
- Key tools: view, create, edit

## Usage stats
- Sessions: 2 (May 2026)
- Projects: rewriting, skill
- Avg turns: 48 | Avg duration: extended (multi-hour design sessions)
- Files touched: avg 2 per session (spec documents)
- Commits produced: 0 of 2 sessions (planning phase, no code yet)

## Interaction style
The user provides initial direction then answers questions concisely, often with single words or short phrases ("yes", "1", "both"). They defer details they consider premature ("don't worry about this yet") and focus on high-level decisions. The brainstorming phase involves rapid Q&A rounds before the system produces structured output.
