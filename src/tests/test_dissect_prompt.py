"""Tests for dissection prompt template builder."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.dissect_prompt import build_dissect_prompt


def _sample_metadata():
    return {
        "project": "my-app",
        "branch": "feat/auth",
        "duration_minutes": 45,
        "turn_count": 12,
        "files_edited": ["src/auth.py", "src/models.py"],
        "files_created": ["src/jwt.py"],
        "commits": ["abc1234"],
        "skills_used": ["brainstorming", "writing-plans"],
        "agents_used": ["software-engineer", "explore"],
    }


def test_prompt_contains_formatted_turns():
    turns = "1. user: Implement JWT auth\n2. assistant: Created auth module"
    prompt = build_dissect_prompt(turns, _sample_metadata())
    assert turns in prompt


def test_prompt_contains_instructions():
    turns = "1. user: hello\n2. assistant: hi"
    prompt = build_dissect_prompt(turns, _sample_metadata())
    # Prompt should mention key output sections
    assert "Category" in prompt or "category" in prompt.lower()
    assert "Skeleton" in prompt or "skeleton" in prompt.lower()
    assert "Skills" in prompt or "skill" in prompt.lower()
    assert "Flow" in prompt or "flow" in prompt.lower()


def test_prompt_contains_session_metadata():
    turns = "1. user: do stuff"
    metadata = _sample_metadata()
    prompt = build_dissect_prompt(turns, metadata)
    assert "my-app" in prompt
    assert "feat/auth" in prompt
    assert "45" in prompt


def test_prompt_contains_output_format():
    turns = "1. user: do stuff"
    prompt = build_dissect_prompt(turns, _sample_metadata())
    # Should describe the expected markdown structure
    assert "# Session:" in prompt or "Session:" in prompt
    assert "**Category:**" in prompt or "Category:" in prompt
    assert "## Skeleton" in prompt or "Skeleton" in prompt


def test_prompt_handles_empty_skills():
    turns = "1. user: quick fix\n2. assistant: done"
    metadata = _sample_metadata()
    metadata["skills_used"] = []
    metadata["agents_used"] = []
    prompt = build_dissect_prompt(turns, metadata)
    # Should not crash and should still be a valid prompt
    assert "Skeleton" in prompt or "skeleton" in prompt.lower()
    assert turns in prompt


def test_prompt_handles_empty_turns():
    metadata = _sample_metadata()
    prompt = build_dissect_prompt("", metadata)
    # Should still produce a valid prompt structure
    assert "my-app" in prompt
    assert "Category" in prompt or "category" in prompt.lower()
