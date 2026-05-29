"""Tests for skill/agent/tool pattern detection."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.patterns import detect_skills, detect_agents, detect_tools, count_tools


def test_detect_brainstorming_skill():
    text = '<skill-context name="brainstorming">some content</skill-context>'
    assert "brainstorming" in detect_skills(text)


def test_detect_writing_plans_skill():
    text = '<skill-context name="writing-plans">content</skill-context>'
    assert "writing-plans" in detect_skills(text)


def test_detect_no_skills():
    text = "Just a normal response with no skill invocations."
    assert detect_skills(text) == []


def test_detect_software_engineer_agent():
    text = '"agent_type": "software-engineer"'
    assert "software-engineer" in detect_agents(text)


def test_detect_explore_agent():
    text = '"agent_type": "explore"'
    assert "explore" in detect_agents(text)


def test_detect_no_agents():
    text = "No agents delegated here."
    assert detect_agents(text) == []


def test_detect_edit_tool():
    text = '<invoke name="edit">'
    assert "edit" in detect_tools(text)


def test_detect_multiple_tools():
    text = '<invoke name="edit"><invoke name="bash"><invoke name="grep">'
    tools = detect_tools(text)
    assert "edit" in tools
    assert "bash" in tools
    assert "grep" in tools


def test_detect_tool_counts():
    text = '<invoke name="edit"><invoke name="edit"><invoke name="bash">'
    counts = count_tools(text)
    assert counts["edit"] == 2
    assert counts["bash"] == 1
