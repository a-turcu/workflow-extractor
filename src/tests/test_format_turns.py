"""Tests for session turn formatting into LLM-ready input."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from workflow_extractor.format_turns import format_session_turns


def test_user_message_verbatim():
    turns = [{"turn_index": 0, "user_message": "fix the memory leak", "assistant_response": ""}]
    result = format_session_turns(turns)
    assert "Turn 0 [user]: fix the memory leak" in result


def test_agent_reasoning_extracted():
    turns = [{"turn_index": 1, "user_message": None, "assistant_response": "Let me investigate the batch iterator and see what's happening."}]
    result = format_session_turns(turns)
    assert "Turn 1 [agent reasoning]: Let me investigate the batch iterator and see what's happening." in result


def test_tool_calls_as_shorthand():
    turns = [{"turn_index": 1, "user_message": None, "assistant_response": (
        "Let me check.\n"
        '<function_calls>\n<invoke name="view">\n<parameter name="path">src/batch_iter.py</parameter>\n</invoke>\n</function_calls>\n'
        '<function_results>file content here</function_results>'
    )}]
    result = format_session_turns(turns)
    assert "Turn 1 [agent actions]: view(src/batch_iter.py)" in result


def test_tool_outputs_stripped():
    turns = [{"turn_index": 1, "user_message": None, "assistant_response": (
        "Checking.\n"
        '<function_calls>\n<invoke name="view">\n<parameter name="path">src/main.py</parameter>\n</invoke>\n</function_calls>\n'
        '<function_results>\ndef main():\n    pass\n</function_results>'
    )}]
    result = format_session_turns(turns)
    assert "def main():" not in result
    assert "function_results" not in result


def test_skill_context_noted():
    turns = [{"turn_index": 2, "user_message": '<skill-context name="brainstorming">some xml content</skill-context>\nlet\'s think about this differently', "assistant_response": ""}]
    result = format_session_turns(turns)
    assert "Turn 2 [skill invoked: brainstorming]" in result
    assert "skill-context" not in result
    assert "some xml content" not in result
    assert "Turn 2 [user]: let's think about this differently" in result


def test_multiple_tools_in_one_turn():
    turns = [{"turn_index": 1, "user_message": None, "assistant_response": (
        "Let me look.\n"
        '<function_calls>\n'
        '<invoke name="view">\n<parameter name="path">src/batch_iter.py</parameter>\n</invoke>\n'
        '<invoke name="grep">\n<parameter name="command">memory</parameter>\n<parameter name="path">src/</parameter>\n</invoke>\n'
        '</function_calls>'
    )}]
    result = format_session_turns(turns)
    assert "Turn 1 [agent actions]: view(src/batch_iter.py), grep(src/)" in result


def test_empty_user_message_skipped():
    turns = [{"turn_index": 0, "user_message": "", "assistant_response": "Hello!"}]
    result = format_session_turns(turns)
    assert "[user]:" not in result
    assert "Turn 0 [agent reasoning]: Hello!" in result


def test_truncation_on_large_input():
    long_reasoning = "A" * 10000
    turns = [{"turn_index": i, "user_message": None, "assistant_response": long_reasoning} for i in range(10)]
    result = format_session_turns(turns)
    assert len(result) <= 55000  # some tolerance for markers
    assert "[truncated]" in result


def test_malformed_xml_graceful():
    turns = [{"turn_index": 1, "user_message": None, "assistant_response": (
        "Some reasoning\n<function_calls>\n<invoke name=\"view\">\n<parameter name=\"path\">src/main.py"
        # Missing closing tags
    )}]
    result = format_session_turns(turns)
    assert "[parse warning]" in result
    # Must not crash
    assert "Turn 1" in result
