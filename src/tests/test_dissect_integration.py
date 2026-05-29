"""End-to-end integration tests for the dissect pipeline."""
import sys
import os
import subprocess
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from workflow_extractor.dissect import dissect_session, dissect_all
from workflow_extractor.write_dissection import write_dissection

FIXTURE_DB = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")
SRC_DIR = os.path.join(os.path.dirname(__file__), "..")


def test_full_pipeline_produces_prompts_for_all_sessions():
    """dissect_all on fixture DB returns 5 items (one per session)."""
    results = dissect_all(FIXTURE_DB, min_turns=1)
    assert len(results) == 5
    session_ids = [r["session_id"] for r in results]
    assert set(session_ids) == {"s1", "s2", "s3", "s4", "s5"}


def test_prompt_contains_user_messages():
    """For session s1, the prompt contains 'JWT auth' from the user's first message."""
    result = dissect_session(FIXTURE_DB, "s1")
    assert "JWT auth" in result


def test_prompt_contains_metadata():
    """For session s1, prompt contains project name and branch."""
    result = dissect_session(FIXTURE_DB, "s1")
    assert "project-a" in result
    assert "feature/auth" in result


def test_formatted_turns_no_raw_xml():
    """Generated prompts should NOT contain raw <function_calls> or <function_results> blocks.

    The format_turns module strips well-formed function_calls/function_results XML
    and converts tool invocations into shorthand notation.
    """
    results = dissect_all(FIXTURE_DB, min_turns=1)
    for item in results:
        prompt = item["prompt"]
        assert "<function_calls>" not in prompt, \
            f"Raw <function_calls> found in session {item['session_id']}"
        assert "<function_results>" not in prompt, \
            f"Raw <function_results> found in session {item['session_id']}"


def test_write_dissection_integration():
    """Run dissect_session for s1, then write_dissection, verify file exists with content."""
    prompt = dissect_session(FIXTURE_DB, "s1")
    assert prompt  # non-empty

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = write_dissection(prompt, "s1", tmp_dir, force=True)
        assert path != ""
        assert os.path.exists(path)
        assert path.endswith(".md")

        with open(path) as f:
            content = f.read()
        assert "JWT auth" in content
        assert "project-a" in content


def test_cli_dissect_writes_files():
    """Subprocess: run dissect CLI and verify .md files are created."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        result = subprocess.run(
            ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "dissect",
             "--db", FIXTURE_DB, "--output-dir", tmp_dir, "--force", "--min-turns", "1"],
            capture_output=True, text=True, cwd=SRC_DIR,
        )
        assert result.returncode == 0, f"CLI failed: {result.stderr}"

        md_files = [f for f in os.listdir(tmp_dir) if f.endswith(".md")]
        assert len(md_files) == 5, f"Expected 5 .md files, got {len(md_files)}: {md_files}"


def test_cli_dissect_limit():
    """Subprocess: run with --limit 2 and verify only 2 files written."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        result = subprocess.run(
            ["/usr/bin/python3.11", "-m", "workflow_extractor.cli", "dissect",
             "--db", FIXTURE_DB, "--output-dir", tmp_dir, "--force", "--limit", "2", "--min-turns", "1"],
            capture_output=True, text=True, cwd=SRC_DIR,
        )
        assert result.returncode == 0, f"CLI failed: {result.stderr}"

        md_files = [f for f in os.listdir(tmp_dir) if f.endswith(".md")]
        assert len(md_files) == 2, f"Expected 2 .md files, got {len(md_files)}: {md_files}"


def test_pipeline_handles_no_skills_session():
    """Session s4 (no skills) still produces a valid prompt."""
    result = dissect_session(FIXTURE_DB, "s4")
    assert result != ""
    assert isinstance(result, str)
    # Should contain the user message about fixing a typo
    assert "typo" in result or "readme" in result.lower()
