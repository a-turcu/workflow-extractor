"""Tests for dissect orchestration and CLI subcommand."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from workflow_extractor.dissect import dissect_session, dissect_all

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")
SRC_DIR = os.path.join(os.path.dirname(__file__), "..")


def test_dissect_session_reads_from_db():
    """Given fixture DB and session 's1', returns non-empty prompt string."""
    result = dissect_session(FIXTURE_DB, "s1")
    assert result != ""
    assert isinstance(result, str)


def test_dissect_session_contains_user_messages():
    """The prompt contains the user's messages from s1."""
    result = dissect_session(FIXTURE_DB, "s1")
    assert "JWT auth module" in result
    assert "rate limiting" in result


def test_dissect_session_includes_metadata():
    """Prompt contains project name and branch."""
    result = dissect_session(FIXTURE_DB, "s1")
    assert "project-a" in result
    assert "feature/auth" in result


def test_dissect_all_returns_all_sessions():
    """dissect_all on fixture DB returns 5 items."""
    results = dissect_all(FIXTURE_DB, min_turns=1)
    assert len(results) == 5


def test_dissect_all_respects_since_filter():
    """since='2026-05-05' returns fewer sessions."""
    results_all = dissect_all(FIXTURE_DB, min_turns=1)
    results_filtered = dissect_all(FIXTURE_DB, since="2026-05-05", min_turns=1)
    assert len(results_filtered) < len(results_all)
    assert len(results_filtered) > 0


def test_dissect_all_respects_limit():
    """limit=2 returns only 2 items."""
    results = dissect_all(FIXTURE_DB, limit=2, min_turns=1)
    assert len(results) == 2


def test_dissect_session_unknown_id_returns_empty():
    """Unknown session_id returns empty string."""
    result = dissect_session(FIXTURE_DB, "nonexistent-session-id")
    assert result == ""


def test_cli_dissect_dry_run():
    """subprocess test: dissect --dry-run prints prompt to stdout."""
    result = subprocess.run(
        ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "dissect",
         "--db", FIXTURE_DB, "--session", "s1", "--dry-run"],
        capture_output=True,
        text=True,
        cwd=SRC_DIR,
    )
    assert result.returncode == 0, f"stderr: {result.stderr}"
    assert "JWT auth module" in result.stdout
    assert "Session Metadata" in result.stdout


def test_cli_existing_behavior_preserved():
    """subprocess test: existing --json flag still works without subcommand."""
    result = subprocess.run(
        ["/usr/bin/python3.11", "-m", "workflow_extractor.cli",
         "--db", FIXTURE_DB, "--json", "--min-cluster", "3"],
        capture_output=True,
        text=True,
        cwd=SRC_DIR,
    )
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert "clusters" in data
