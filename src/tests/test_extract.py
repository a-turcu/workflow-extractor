"""Tests for session extraction."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from workflow_extractor.extract import extract_sessions

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")


def test_extract_returns_all_sessions():
    sessions = extract_sessions(FIXTURE_DB)
    assert len(sessions) == 5


def test_extract_session_has_required_fields():
    sessions = extract_sessions(FIXTURE_DB)
    s = sessions[0]
    for field in ["session_id", "created_at", "duration_minutes", "project", "branch",
                  "turn_count", "user_messages", "files_edited", "files_created",
                  "commits", "skills_used", "agents_used", "dominant_tools"]:
        assert field in s, f"Missing field: {field}"


def test_extract_detects_skills_in_session():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert "brainstorming" in s1["skills_used"]


def test_extract_detects_agents_in_session():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert "software-engineer" in s1["agents_used"]


def test_extract_collects_all_user_messages():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert len(s1["user_messages"]) == 3
    assert "JWT auth" in s1["user_messages"][0]
    assert "rate limiting" in s1["user_messages"][2]


def test_extract_counts_files():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["files_created"] == 1
    assert s1["files_edited"] == 1


def test_extract_counts_commits():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["commits"] == 1


def test_extract_calculates_duration():
    sessions = extract_sessions(FIXTURE_DB)
    s1 = next(s for s in sessions if s["session_id"] == "s1")
    assert s1["duration_minutes"] == 45


def test_extract_with_since_filter():
    sessions = extract_sessions(FIXTURE_DB, since="2026-05-05")
    assert all(s["created_at"] >= "2026-05-05" for s in sessions)


def test_extract_with_project_filter():
    sessions = extract_sessions(FIXTURE_DB, project="project-a")
    assert all("project-a" in s["project"] for s in sessions)


def test_extract_no_skills_session():
    sessions = extract_sessions(FIXTURE_DB)
    s4 = next(s for s in sessions if s["session_id"] == "s4")
    assert s4["skills_used"] == []
    assert s4["agents_used"] == []
