"""Tests for skill candidate detection."""
import sys, os, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.skill_candidate import (
    slugify_pattern_name,
    extract_pattern_name,
    extract_frequency,
    scan_local_skills,
    CandidateResult,
    build_candidate_section,
)


def test_slugify_basic():
    assert slugify_pattern_name("Job Failure → Root Cause Diagnosis") == "job-failure-root-cause-diagnosis"


def test_slugify_arrows_and_slashes():
    assert slugify_pattern_name("Config/Setup → Init → Status Check") == "config-setup-init-status-check"


def test_slugify_collapse_hyphens():
    result = slugify_pattern_name("A  →  B")
    assert "--" not in result
    assert result == "a-b"


def test_extract_pattern_name():
    content = "# Pattern: Job Failure → Root Cause\n\n**Frequency:** 5/10"
    assert extract_pattern_name(content) == "Job Failure → Root Cause"


def test_extract_pattern_name_missing():
    assert extract_pattern_name("no pattern header here") is None


def test_extract_frequency():
    content = "**Frequency:** 7/33 sessions"
    assert extract_frequency(content) == (7, 33)


def test_extract_frequency_missing():
    assert extract_frequency("no frequency") == (0, 0)


def test_scan_local_skills_finds_dir(tmp_path):
    (tmp_path / "my-skill").mkdir()
    (tmp_path / "my-skill" / "SKILL.md").write_text("---\nname: my-skill\n---\n")
    skills = scan_local_skills(str(tmp_path))
    assert "my-skill" in skills


def test_scan_local_skills_empty_dir(tmp_path):
    assert scan_local_skills(str(tmp_path)) == []


def test_build_candidate_section_no_match():
    result = CandidateResult(
        pattern_name="Job Failure Fix",
        frequency=7,
        total=33,
        local_match=None,
        ecosystem_match=None,
    )
    section = build_candidate_section(result)
    assert "✅ Candidate" in section
    assert "7/33" in section


def test_build_candidate_section_local_match():
    result = CandidateResult(
        pattern_name="Job Failure Fix",
        frequency=7,
        total=33,
        local_match="systematic-debugging",
        ecosystem_match=None,
    )
    section = build_candidate_section(result)
    assert "⚠️" in section
    assert "systematic-debugging" in section


def test_build_candidate_section_ecosystem_match():
    result = CandidateResult(
        pattern_name="Job Failure Fix",
        frequency=7,
        total=33,
        local_match=None,
        ecosystem_match={"name": "debug-helper", "install": "npx skills add org/debug-helper"},
    )
    section = build_candidate_section(result)
    assert "🔍" in section
    assert "npx skills add" in section
