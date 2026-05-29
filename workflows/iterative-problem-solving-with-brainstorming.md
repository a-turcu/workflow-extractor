# Iterative Problem-Solving with Brainstorming

## When to use
When tackling complex, multi-step technical problems that require exploration before implementation — typically debugging production issues, optimizing pipelines, or adding quality mechanisms to existing systems. The task is not fully specified upfront; the developer discovers requirements through investigation.

## Workflow steps
1. **User provides symptom or goal** — Pastes error logs, references specific files/paths, or describes a high-level objective (e.g., "the tokenization script is slow", "detect poorly rewritten samples")
2. **Exploration phase** — User asks investigative questions ("remind me what we were doing", "how long will this take", "what mechanisms do we have in place")
3. **Brainstorming skill invoked** — Used to explore solution approaches when multiple paths are possible
4. **User steers direction** — Short corrective messages ("also change the names", "disregard it", "no use FastAPI not Flask") redirect the approach
5. **Implementation in chunks** — User requests specific actions one at a time, reviewing output between steps
6. **Commit or deploy** — User requests commits or job submission once satisfied

## Skills & agents used
- Skills: `brainstorming`
- Agents: (none — direct interaction)
- Key tools: edit, bash, view

## Usage stats
- Sessions: 5 (May 2026)
- Projects: data-processing, rewriting, skill
- Avg turns: 18 | Avg duration: variable (short bursts to multi-hour)
- Files touched: avg 6 per session
- Commits produced: 3 of 5 sessions

## Interaction style
Specification-by-discovery: the user rarely provides a complete spec upfront. Instead, they explore the problem space through questions, investigate current state, then iteratively build toward a solution. Frequent short corrections steer direction ("also do X", "disregard that", "use Y instead"). Error logs and file references are pasted directly as context.
