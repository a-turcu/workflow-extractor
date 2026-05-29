"""Tests for CLI pipeline integration."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")
SRC_DIR = os.path.join(os.path.dirname(__file__), "..")


def test_cli_json_output():
    result = subprocess.run(
        ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "3"],
        capture_output=True,
        text=True,
        cwd=SRC_DIR,
    )
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert "clusters" in data
    assert len(data["clusters"]) >= 1


def test_cli_json_cluster_structure():
    result = subprocess.run(
        ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "3"],
        capture_output=True,
        text=True,
        cwd=SRC_DIR,
    )
    data = json.loads(result.stdout)
    cluster = data["clusters"][0]
    assert "skills" in cluster
    assert "agents" in cluster
    assert "session_count" in cluster
    assert "user_messages" in cluster
    assert "aggregate" in cluster


def test_cli_min_cluster_filter():
    result = subprocess.run(
        ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "--db", FIXTURE_DB, "--json", "--min-cluster", "10"],
        capture_output=True,
        text=True,
        cwd=SRC_DIR,
    )
    data = json.loads(result.stdout)
    assert data["clusters"] == []
