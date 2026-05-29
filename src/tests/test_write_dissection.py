"""Tests for dissection output writer."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.write_dissection import write_dissection, sanitize_filename


def test_writes_markdown_file(tmp_path):
    content = "# Dissection\n\nSome analysis content."
    path = write_dissection(content, "session-123", str(tmp_path))
    assert os.path.exists(path)
    assert open(path).read() == content


def test_creates_output_dir(tmp_path):
    out_dir = str(tmp_path / "nested" / "dir")
    path = write_dissection("content", "abc", out_dir)
    assert os.path.isdir(out_dir)
    assert os.path.exists(path)


def test_filename_from_session_id():
    assert sanitize_filename("abc-123") == "abc-123"
    assert sanitize_filename("a/b/c") == "a-b-c"
    assert sanitize_filename("hello world!@#") == "hello-world"
    assert sanitize_filename("--leading--") == "leading"
    assert sanitize_filename("!!!") == "unknown"
    assert sanitize_filename("550e8400-e29b-41d4-a716-446655440000") == "550e8400-e29b-41d4-a716-446655440000"


def test_skips_existing_unless_force(tmp_path):
    write_dissection("original", "sess", str(tmp_path))
    result = write_dissection("new content", "sess", str(tmp_path), force=False)
    assert result == ""
    assert open(tmp_path / "sess.md").read() == "original"


def test_overwrites_with_force(tmp_path):
    write_dissection("original", "sess", str(tmp_path))
    result = write_dissection("new content", "sess", str(tmp_path), force=True)
    assert result != ""
    assert open(tmp_path / "sess.md").read() == "new content"


def test_returns_path_on_write(tmp_path):
    result = write_dissection("content", "my-session", str(tmp_path))
    assert result == str(tmp_path / "my-session.md")


def test_returns_empty_on_skip(tmp_path):
    write_dissection("content", "my-session", str(tmp_path))
    result = write_dissection("other", "my-session", str(tmp_path), force=False)
    assert result == ""
