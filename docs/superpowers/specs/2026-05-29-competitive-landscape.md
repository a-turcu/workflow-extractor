
---

## 🔍 AI Workflow Profiler — Competitive Landscape Research Report

### Summary

The competitive space has exploded in 2025–2026 across **five distinct layers**: agent/skill marketplaces (led by the new open `SKILL.md` standard), workflow sharing platforms (Zapier/n8n/CrewAI), AI usage analytics (GitHub Copilot Metrics API, DX, Waydev), developer portfolio platforms (mostly GitHub READMEs), and prompt/template libraries (PromptBase, LangChain Hub, awesome-cursorrules). The most important finding: **no existing platform automatically extracts workflow patterns from how developers actually interact with AI coding agents and turns that into shareable profiles.** All current sharing mechanisms require manual authorship. That is the white space.

---

## Category 1 — Agent / Skill Marketplaces

### 1. OpenAI GPT Store
- **URL:** https://chatgpt.com/gpts
- **What it does:** A curated marketplace (launched Jan 2024) where users can build and share custom GPTs — AI assistants with custom instructions, tools, and knowledge. Millions of GPTs publicly listed.
- **Relation to our concept:** Closest thing to "sharing an AI skill profile" for general consumers. Developers publish what their GPT does as a template others can copy.
- **Key differentiator:** GPTs are static instruction bundles (system prompts + tool configs). They're not extracted from observed usage patterns; they're hand-crafted up-front. No workflow analytics, no behavioral profiling, no developer-specific focus.

---

### 2. agentskills.io (Open Standard by Anthropic)
- **URL:** https://agentskills.io
- **What it does:** An open specification (released ~Dec 2025) for extending AI agent capabilities via simple `SKILL.md` files. Each skill is a folder with a `SKILL.md` instruction file plus optional scripts, templates, and references. Claude Code, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor, and 40+ other agents have adopted it.
- **Relation to our concept:** The SKILL.md format is directly relevant — it's the container format emerging as the "shareable unit" for AI agent behaviors. Our profiler could generate SKILL.md outputs from observed patterns.
- **Key differentiator:** Agentskills.io is a *format specification*, not a profiler or discovery engine. It tells you how to package a skill but not how to discover or extract it from behavior.

---

### 3. SkillsMP Marketplace
- **URL:** https://skillsmp.com
- **What it does:** Auto-indexes 1.2M+ `SKILL.md` files from GitHub, organized by category, update time, star count, and occupation. Functions like a search engine/app store for agent skills compatible with Claude Code, Codex, and other agents.
- **Relation to our concept:** The discovery layer our profiler would complement. If our tool extracts and publishes profiles as SKILL.md files, SkillsMP is where they'd be found.
- **Key differentiator:** Pure index/catalog. No behavioral capture, no profiling, no analytics. You submit skills manually; it doesn't generate them from usage.

---

### 4. SkillKit (rohitg00/skillkit)
- **URL:** https://github.com/rohitg00/skillkit / https://skillkit.sh
- **What it does:** A package manager (`npx skillkit add`) for AI agent skills. Draws from 400K+ skills across 31 sources (GitHub, local, etc.) and auto-translates between 46 different agent skill formats (Claude Code, Cursor, Copilot, Windsurf, Codex, etc.). Includes `skillkit recommend` (stack-aware recommendations from your codebase), `skillkit memory` (capture session learnings), and `skillkit generate` (generate new skills from plain English).
- **Relation to our concept:** Very adjacent — especially `skillkit recommend` (reads your repo, suggests relevant skills) and `skillkit memory` (captures learnings from sessions). The memory feature is the closest existing analog to extracting workflow patterns.
- **Key differentiator:** SkillKit captures *what to do* (skill instructions) not *how you personally work*. It doesn't profile developer behavior, create shareable user profiles, or analyze interaction patterns across sessions. Memory is per-session, not cross-session behavioral analytics.

---

### 5. Awesome Copilot (github/awesome-copilot)
- **URL:** https://github.com/github/awesome-copilot / https://awesome-copilot.github.com
- **What it does:** GitHub's official community repo of hand-crafted Copilot agents, instructions, skills, hooks, and agentic workflows. Installable via `copilot plugin install <name>@awesome-copilot`. Includes a full Learning Hub and machine-readable `llms.txt`.
- **Relation to our concept:** The "reference curriculum" layer — if we generate profiles/templates, this is the community channel into which Copilot-specific outputs could flow.
- **Key differentiator:** 100% manually authored contributions. No analytics. No automated extraction of patterns. No developer-specific profiling.

---

### 6. agent-skill.co / Awesome Agent Skills Directory
- **URL:** https://agent-skill.co (frontend for https://github.com/heilcheng/awesome-agent-skills)
- **What it does:** Community-curated catalog of agent skills verified for real engineering teams, organized by category. Official skills from Anthropic (docx, pptx, pdf, mcp-builder), OpenAI (Cloudflare deploy, Linear, Figma), Google Gemini, Hugging Face, Replicate, and community skills.
- **Relation to our concept:** A curated human-vetted index. Our profiler's outputs would be candidates for listing here.
- **Key differentiator:** Manually curated, focused on task-type skills (document creation, deployment, etc.) rather than individual developer workflow profiles.

---

## Category 2 — Workflow Sharing Platforms

### 7. Zapier Templates
- **URL:** https://zapier.com/templates
- **What it does:** Pre-built app automation workflows (AI starter kits, marketing, HR, RevOps, etc.) ready to copy into your own Zapier account.
- **Relation to our concept:** General-purpose workflow sharing. The template-sharing model is what we're replicating for the AI coding agent domain.
- **Key differentiator:** Business app automation (Slack + Gmail + CRM), not developer AI coding workflows. Templates are authored, not extracted from usage data. No behavioral analytics.

---

### 8. n8n Community Workflows
- **URL:** https://n8n.io/workflows/
- **What it does:** 9,869+ workflow automation templates spanning AI, sales, IT ops, document ops. Community contributors earn via affiliate program.
- **Relation to our concept:** Largest open workflow library. The scale and community model is instructive; n8n also has deep AI/LLM workflow templates that partially overlap with our space.
- **Key differentiator:** General automation platform (not developer-AI-session specific). Workflows are visual node graphs, manually built, not behavioral extractions.

---

### 9. CrewAI + CrewAI Discovery
- **URL:** https://crewai.com
- **What it does:** Enterprise multi-agent orchestration platform used by 63% of the Fortune 500. **Discovery** feature (new as of 2026) analyzes "billions of agent runs" to surface automation opportunities ranked by effort/value/readiness, presented as shareable presentations for team alignment. Control Plane provides real-time tracing of every LLM call, tool call, and memory read.
- **Relation to our concept:** CrewAI Discovery is the most direct parallel to our behavioral profiling idea — it mines patterns from actual agent runs to recommend what to automate. However, it operates at the *enterprise process* level (e.g., "automate your JIRA ticketing"), not at the *individual developer workflow* level (e.g., "here's how Alice uses Claude Code vs. how Bob does it").
- **Key differentiator:** Enterprise automation discovery for business processes. Not focused on developer-to-developer AI coding workflow knowledge sharing. Closed platform (you can't share your Discovery outputs with the broader developer community).

---

### 10. LangChain Hub / LangSmith
- **URL:** https://smith.langchain.com/hub
- **What it does:** Community hub for sharing LangChain prompts, chains, and agents. LangSmith adds tracing, evaluation, and annotation of LLM runs.
- **Relation to our concept:** LangSmith's run tracing is adjacent to profiling AI usage, but it's for LangChain application developers building AI products, not individual developers using Copilot/Cursor/Claude Code for their own coding.
- **Key differentiator:** LLM *application* development tool. Not focused on developer workflow patterns within AI coding agents.

---

### 11. Dify.ai
- **URL:** https://dify.ai
- **What it does:** Open-source platform for building agentic workflows and RAG pipelines with a no-code/low-code interface, plugin marketplace, and observability. Acquired by Workday (via Flowise also being acquired).
- **Relation to our concept:** Includes a community plugin marketplace and workflow sharing for AI applications.
- **Key differentiator:** Workflow builder for AI products/chatbots, not a behavioral profiling tool for developer AI coding sessions.

---

### 12. Microsoft Prompt Flow
- **URL:** https://github.com/microsoft/promptflow
- **What it does:** Open-source toolkit for LLM app development: create/iterate/test/evaluate flows linking LLMs + prompts + Python + tools. Cloud version in Azure AI Studio.
- **Relation to our concept:** Flow definitions are shareable YAML/JSON workflow specs. VS Code extension available.
- **Key differentiator:** Infrastructure for building LLM *applications* in enterprise settings. Not a developer-facing behavioral profiler or knowledge-sharing layer for individual AI coding sessions.

---

### 13. Pro Workflow (rohitg00/pro-workflow)
- **URL:** https://github.com/rohitg00/pro-workflow
- **What it does:** A self-correcting memory + persistent wiki system for Claude Code. Corrections automatically become FTS5-indexed rules that persist across sessions. An auto-research loop grows topic wikis. Includes 34 skills, 8 agents, 22 commands, 37 hook scripts. Installable via SkillKit to 32+ agents.
- **Relation to our concept:** **Closest existing parallel.** Pro Workflow captures what a developer teaches their agent over time and turns it into reusable session memory. It demonstrates both the demand for persistent workflow knowledge and the per-developer nature of these patterns.
- **Key differentiator:** Self-improvement tool for one developer's agent, not a profiling/sharing platform. No analytics dashboard, no "profile export," no team-level sharing, no discovery of what patterns work best.

---

### 14. Skill-Flow (VintLin/skill-flow)
- **URL:** https://github.com/VintLin/skill-flow
- **What it does:** Desktop app + CLI for installing, managing, and sharing skill bundles across all major coding agents (Claude Code, Cursor, Copilot, Gemini CLI, OpenCode, Windsurf, Roo Code, Cline, Amp, Kiro, etc.). Imports from skills.sh, GitHub, local sources; deploys to multiple agents simultaneously.
- **Relation to our concept:** The distribution/installation layer. If we generate shareable profiles as skill bundles, skill-flow is a plausible delivery mechanism.
- **Key differentiator:** Pure package manager/deployer. No behavioral capture, profiling, or analytics.

---

### 15. Ophel Atlas (urzeye/ophel)
- **URL:** https://github.com/urzeye/ophel
- **What it does:** Browser extension that turns AI chat conversations (ChatGPT, Claude, etc.) into organized, navigable documents with real-time outlines, bookmarks, prompt libraries, folder organization, conversation export (Markdown/JSON), and usage statistics (token estimates, conversation counts by site and time).
- **Relation to our concept:** Ophel is partly behavioral — it tracks your AI usage patterns (token usage per site, conversation history) and surfaces a prompt library from your own usage. The closest thing to a personal AI workflow capture tool currently available.
- **Key differentiator:** Passive capture of web-based chat UIs only. No integration with CLI agents (Claude Code, Cursor CLI, Copilot CLI). No team sharing of profiles. No pattern extraction algorithms. More a "conversation organizer" than a "workflow profiler."

---

## Category 3 — AI Usage Analytics / Profiling

### 16. GitHub Copilot Metrics API
- **URL:** https://docs.github.com/en/rest/copilot/copilot-metrics
- **What it does:** Official REST API providing org/team-level Copilot usage data: total active users, engaged users by editor (VS Code, Neovim, etc.) and language (Python, Ruby, Go, TypeScript), code suggestion/acceptance counts and line counts, chat insertion/copy events, PR summaries.
- **Relation to our concept:** The most authoritative source of raw Copilot usage data. Our tool could consume this API as one input signal.
- **Key differentiator:** Aggregate, anonymous metrics only. Measures *how much* Copilot is used, not *how* developers integrate it into their workflows. No individual developer profiling, no workflow pattern extraction, no template generation, no sharing.

---

### 17. DX (Developer Intelligence Platform)
- **URL:** https://getdx.com / https://getdx.com/ai-measurement
- **What it does:** Research-designed developer intelligence platform with a dedicated AI Measurement module. Tracks: AI adoption rates by team/role/seniority, AI-authored code percentage by commit/PR/repo, vendor A/B testing for ROI, workflow optimization, and AI enablement programs. Includes DX AI — an AI copilot for engineering leaders that continuously delivers insights and flags risks.
- **Relation to our concept:** The most direct analytics competitor. DX measures developer AI adoption and impact (productivity correlation, before/after analysis) and even has an "AI workflow optimization" module.
- **Key differentiator:** Enterprise analytics platform for engineering *leaders*, not for individual developers to learn from each other. Measures outcomes (code acceptance rates, PR cycle times) not workflow patterns (how does Alice set up her CLAUDE.md, what skills does she chain, how does she decompose tasks). No peer learning, no profile sharing.

---

### 18. Waydev
- **URL:** https://waydev.co
- **What it does:** Y Combinator-backed engineering intelligence platform with explicit AI modules: AI Adoption tracking, AI Impact analysis, AI ROI calculation, DORA Metrics, SPACE Framework, plus AI Predictability, AI Coach, and AI Agent features. Integrates across the full engineering stack.
- **Relation to our concept:** Adjacent analytics platform. The "AI Coach" and "AI Agent" modules suggest movement toward prescriptive guidance based on AI usage data.
- **Key differentiator:** Enterprise velocity/productivity analytics for managers. Not a peer learning or workflow profiling tool. No developer-facing profile sharing.

---

### 19. AgentOps
- **URL:** https://agentops.ai
- **What it does:** Developer platform for tracing, debugging, and deploying AI agents. Visualizes LLM calls, tool calls, multi-agent interactions; provides time-travel debugging; tracks token costs; supports fine-tuning on saved completions. Free tier: 5,000 events/month. Integrates with CrewAI, Autogen, 400+ LLMs.
- **Relation to our concept:** Provides the raw observability infrastructure that our profiler could build on top of — session replay and event tracing are foundational capabilities.
- **Key differentiator:** Infrastructure-level observability for developers building AI *products*, not for developers *using* AI coding agents. No developer persona profiles, no peer sharing.

---

### 20. Langfuse
- **URL:** https://langfuse.com
- **What it does:** Open-source LLM engineering platform (MIT, 10B+ observations/month, YC W23) for tracing, prompt management, evaluation, and experimentation. Used by 100,000+ engineers at Canva, Adobe, Khan Academy, Intuit, etc. Recently released a SKILL.md for coding agent integration.
- **Relation to our concept:** The de facto open-source observability standard for LLM apps. Langfuse traces provide the raw material (what prompts worked, which chains performed best) that a workflow profiler could distill.
- **Key differentiator:** Backend observability for AI *application builders*, not behavioral profiling for AI *tool users* (Copilot/Cursor/Claude Code users). No individual developer profiles, no peer knowledge sharing.

---

### 21. Caliber (caliber-ai-org/ai-setup)
- **URL:** https://github.com/caliber-ai-org/ai-setup
- **What it does:** Analyzes your AI agent config files (CLAUDE.md, `.cursor/rules/`, AGENTS.md, `copilot-instructions.md`) against your actual codebase filesystem, scoring them on a 100-point scale across FILES & SETUP, QUALITY, GROUNDING, ACCURACY, FRESHNESS, and BONUS dimensions. Score is deterministic (no LLM). Generates or improves configs via a `/setup-caliber` agent skill.
- **Relation to our concept:** **Highly relevant.** Caliber is essentially a "quality profiler" for your AI agent configuration. The "Caliber Score" (e.g., 94/100, Grade A) is a directly analogous concept to our "AI Workflow Profile score/badge." The diff-based config improvement flow mirrors what our profiler would do.
- **Key differentiator:** Caliber scores your *current config quality* (does your CLAUDE.md accurately reflect your codebase?), not your *workflow behavior patterns* (how do you actually use Claude Code in practice — do you prefer batch mode? do you write specs first? do you break tasks into parallel agents?). No session analytics, no inter-developer comparison, no template extraction from behavior.

---

## Category 4 — Developer Profile / Portfolio Platforms

### 22. GitHub Profile READMEs
- **URL:** https://github.com/{username}
- **What it does:** Developer self-presentation pages on GitHub, increasingly customized with stats widgets (github-readme-stats), contribution graphs, tech stack badges, Wakatime coding time displays.
- **Relation to our concept:** The natural distribution channel for AI workflow profiles — our "shareable profile" could be a README section or a linked profile page that shows a developer's AI coding style.
- **Key differentiator:** Entirely manual and static. No behavioral data capture. No AI usage analytics. The medium exists; the AI workflow profiler content doesn't.

---

### 23. dev.to / Hashnode / Medium
- **URL:** https://dev.to
- **What it does:** Developer blogging and portfolio platforms where developers share tutorials, workflow writeups, and tool reviews.
- **Relation to our concept:** Ad-hoc, manual workflow sharing happens here today (e.g., "How I use Claude Code for TDD"). Our tool would automate the extraction of what these blog posts describe manually.
- **Key differentiator:** Unstructured text, no data capture, no templates or reusable artifacts, completely manual authorship.

---

## Category 5 — AI Prompt / Template Libraries

### 24. PromptBase
- **URL:** https://promptbase.com
- **What it does:** Marketplace for buying and selling prompts for image generation (Midjourney, DALL-E, ChatGPT Image, Gemini) and text models. Monetized: sellers earn per-prompt.
- **Relation to our concept:** The commercial prompt-selling model. The "sell your AI workflow template" monetization angle is validated here.
- **Key differentiator:** Focused almost entirely on creative/image generation prompts. No developer coding workflow templates, no behavioral extraction, no skill packaging format.

---

### 25. prompts.chat (f/prompts.chat)
- **URL:** https://github.com/f/prompts.chat (formerly Awesome ChatGPT Prompts)
- **What it does:** Open-source community collection of system prompts for ChatGPT personas (e.g., "Act as a Linux Terminal," "Act as a Code Reviewer"). Self-hostable for organizations.
- **Relation to our concept:** The oldest and most-starred prompt community. Demonstrates strong demand for shareable AI interaction patterns — 10,048+ repos tagged `prompt-engineering`.
- **Key differentiator:** Static, hand-crafted system prompts for chat UIs. Not developer-workflow-specific, not extracted from usage, no skill packaging, no analytics.

---

### 26. PatrickJS/awesome-cursorrules
- **URL:** https://github.com/PatrickJS/awesome-cursorrules
- **What it does:** Community-curated collection of Cursor AI `.mdc` Project Rules files organized by framework/language/stack (Angular, Next.js, TypeScript, React Native, etc.). Rules define how Cursor should behave for specific project types (coding style, architecture conventions, preferred libraries).
- **Relation to our concept:** Very directly adjacent — `.cursorrules` / `.mdc` files ARE developer AI workflow templates for Cursor. This repo is essentially a manually-curated version of what our profiler would auto-generate.
- **Key differentiator:** Entirely manual curation of hand-authored rules, organized by tech stack rather than by individual developer's behavioral profile. No usage analytics, no extraction from observed patterns.

---

### 27. Anthropic Official Skills (anthropics/skills)
- **URL:** https://github.com/anthropics/skills (via agent-skill.co)
- **What it does:** Official Anthropic-published SKILL.md files bundled with Claude Code: docx, pptx, xlsx, pdf, mcp-builder, frontend-design, webapp-testing, algorithmic-art, canvas-design. Each skill is a folder with `SKILL.md` instructions plus scripts.
- **Relation to our concept:** These are "blessed" templates from Anthropic. Our profiler generates developer-specific equivalents of these — but derived from actual behavioral patterns rather than expert authorship.
- **Key differentiator:** Expert-authored, task-domain skills (document creation, testing), not individual developer workflow profiles.

---

### 28. MDA Open Spec (sno-ai/mda)
- **URL:** https://github.com/sno-ai/mda / https://mda.sno.dev
- **What it does:** A Markdown superset for agent-facing documents. Write one `.mda` source file and compile it to `SKILL.md` (agentskills.io), `AGENTS.md` (AAIF), `MCP-SERVER.md`, and `CLAUDE.md` simultaneously. Includes cryptographic integrity digests and Sigstore-anchored signatures for tamper-evidence. Multi-language README (EN/CN/DE/ES/FR/RU/KO/JA/HI).
- **Relation to our concept:** Highly relevant for the *output format* of our profiler. If we generate shareable profiles, MDA is the standard way to write them once and distribute across all agent runtimes.
- **Key differentiator:** A compiler/format tool, not a profiler or analytics tool. It doesn't extract patterns — it distributes them once you've written them.

---

### 29. dair-ai / Prompt Engineering Guide
- **URL:** https://github.com/dair-ai/Prompt-Engineering-Guide
- **What it does:** Comprehensive research-backed guide to prompt engineering, context engineering, RAG, and AI agents. Guides, papers, lessons, notebooks.
- **Relation to our concept:** Educational resource. Our profiler could generate guides customized to a developer's observed patterns.
- **Key differentiator:** Static educational content, not behavioral or personalized.

---

## White Space Analysis: What We're Building vs. What Exists

| Capability | Existing Platforms | AI Workflow Profiler |
|---|---|---|
| Extract patterns from actual usage | ❌ None do this automatically | ✅ Core feature |
| Per-developer behavioral profile | ❌ Only aggregate stats (Copilot Metrics API, DX, Waydev) | ✅ Individual-level profiling |
| Generate shareable templates from behavior | ❌ All templates are hand-authored | ✅ Auto-generated from observed sessions |
| Cross-agent pattern capture | ❌ AgentOps/Langfuse cover only LLM *apps* | ✅ Covers Copilot CLI, Claude Code, Cursor |
| Peer learning / team knowledge transfer | ❌ No platform enables this at the *how-you-work* level | ✅ Core use case |
| Compatible output formats | Partial: SKILL.md, `.cursorrules`, CLAUDE.md exist manually | ✅ Generate into all standard formats |

---

## Gaps and Uncertainties

1. **Claude Code Plugin Marketplace** — Several repos (pro-workflow, SkillKit) reference a `/plugin marketplace add` command, implying Anthropic has a native plugin registry inside Claude Code. The public documentation is sparse; verification requires a live Claude Code session.
2. **skills.sh** — Referenced as a "Vercel-operated leaderboard" for SKILL.md files in multiple repos (skill-flow, awesome-agent-skills). The site returned raw JavaScript at fetch time; couldn't verify full feature set. May be a significant discovery/indexing platform.
3. **Google Antigravity** — Referenced as a coding agent at `antigravity.google` across multiple compatibility tables (agent-skill.co, SkillKit). No public documentation found; likely in private/limited preview.
4. **Kiro (kiro.dev)** — Amazon's new coding agent mentioned in agent-skill.co as supporting SKILL.md. Very new; feature set unconfirmed.
5. **LinearB AI Metrics Dashboard** — Confirmed to exist (referenced in engineering analytics category) but their site rate-limited during fetching; full feature set not verified.
6. **SkillsMP claim of 1.2M skills** — The marketplace claims 1.2M+ indexed skills from GitHub. This may include auto-generated or low-quality entries; the "minimum 2 stars" filter still allows a very large volume.
7. **CrewAI Discovery** — States it learns from "billions of agent runs." This is the most direct commercial analog to our behavioral extraction concept, but operates at business-process level, not individual-developer-workflow level. Worth watching closely.

