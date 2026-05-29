"""Regex patterns for detecting skills, agents, and tools in session text."""
import re
from collections import Counter


SKILL_PATTERN = re.compile(r'skill-context name="([^"]+)"')
AGENT_PATTERN = re.compile(r'"agent_type":\s*"([^"]+)"')
TOOL_PATTERN = re.compile(r'invoke name="([^"]+)"')

KNOWN_SKILLS = {
    "brainstorming", "writing-plans", "systematic-debugging",
    "test-driven-development", "using-superpowers", "executing-plans",
    "verification-before-completion", "dispatching-parallel-agents",
    "subagent-driven-development", "receiving-code-review",
    "requesting-code-review", "using-git-worktrees",
    "finishing-a-development-branch", "writing-skills",
}

KNOWN_AGENTS = {
    "software-engineer", "data-engineer", "data-scientist",
    "documentation-writer", "software-architect", "testing-engineer",
    "ui-ux-expert", "explore", "task", "general-purpose",
    "rubber-duck", "code-review", "research", "security-review",
}

KNOWN_TOOLS = {
    "edit", "create", "bash", "grep", "glob", "view",
    "task", "sql", "ask_user", "web_fetch",
}


def detect_skills(text: str) -> list[str]:
    """Find all skill invocations in text."""
    matches = SKILL_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_SKILLS))


def detect_agents(text: str) -> list[str]:
    """Find all agent delegations in text."""
    matches = AGENT_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_AGENTS))


def detect_tools(text: str) -> list[str]:
    """Find all unique tool invocations in text."""
    matches = TOOL_PATTERN.findall(text)
    return sorted(set(m for m in matches if m in KNOWN_TOOLS))


def count_tools(text: str) -> dict[str, int]:
    """Count tool invocations by type."""
    matches = TOOL_PATTERN.findall(text)
    counts = Counter(m for m in matches if m in KNOWN_TOOLS)
    return dict(counts)
