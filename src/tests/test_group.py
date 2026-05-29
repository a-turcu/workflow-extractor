"""Tests for session grouping logic."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.group import group_sessions


def _make_session(sid, skills, agents):
    return {
        "session_id": sid,
        "created_at": "2026-05-01T08:00:00Z",
        "duration_minutes": 30,
        "project": "test-project",
        "branch": "main",
        "turn_count": 5,
        "user_messages": ["test message"],
        "files_edited": 1,
        "files_created": 0,
        "file_extensions": [".py"],
        "commits": 1,
        "skills_used": skills,
        "agents_used": agents,
        "dominant_tools": ["edit"],
    }


def test_group_clusters_by_skill_agent_combo():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
        _make_session("s4", [], []),
        _make_session("s5", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 1
    assert groups[0]["key"] == (("brainstorming",), ("software-engineer",))
    assert len(groups[0]["sessions"]) == 3


def test_group_respects_min_cluster():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", [], ["explore"]),
        _make_session("s4", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 0


def test_group_multiple_clusters():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
        _make_session("s4", [], ["explore"]),
        _make_session("s5", [], ["explore"]),
        _make_session("s6", [], ["explore"]),
    ]
    groups = group_sessions(sessions, min_cluster=3)
    assert len(groups) == 2


def test_group_includes_aggregate_stats():
    sessions = [
        _make_session("s1", ["brainstorming"], ["software-engineer"]),
        _make_session("s2", ["brainstorming"], ["software-engineer"]),
        _make_session("s3", ["brainstorming"], ["software-engineer"]),
    ]
    sessions[0]["duration_minutes"] = 30
    sessions[1]["duration_minutes"] = 60
    sessions[2]["duration_minutes"] = 45
    groups = group_sessions(sessions, min_cluster=3)
    assert groups[0]["aggregate"]["avg_duration"] == 45
    assert groups[0]["aggregate"]["session_count"] == 3


def test_group_empty_input():
    groups = group_sessions([], min_cluster=3)
    assert groups == []
