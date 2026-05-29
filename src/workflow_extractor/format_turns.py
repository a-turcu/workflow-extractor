"""Format raw session turns into LLM-ready input."""
import re


def format_session_turns(turns: list[dict]) -> str:
    """Format session turns into a concise LLM-readable string.

    Each turn dict has keys: turn_index, user_message, assistant_response.
    """
    lines = []
    for turn in turns:
        idx = turn["turn_index"]
        user_msg = turn.get("user_message")
        assistant_resp = turn.get("assistant_response") or ""

        # Process user message
        if user_msg:
            _format_user_message(idx, user_msg, lines)

        # Process assistant response
        if assistant_resp.strip():
            _format_assistant_response(idx, assistant_resp, lines)

    output = "\n".join(lines)

    # Check truncation threshold
    if len(output) > 50000:
        output = _truncated_format(turns)

    return output


def _format_user_message(idx: int, user_msg: str, lines: list):
    """Format user message, detecting skill-context blocks."""
    # Check for skill-context
    skill_pattern = re.compile(r'<skill-context\s+name="([^"]+)">[^<]*</skill-context>\s*', re.DOTALL)
    skill_matches = skill_pattern.findall(user_msg)

    for skill_name in skill_matches:
        lines.append(f"Turn {idx} [skill invoked: {skill_name}]")

    # Remove skill-context blocks from the message
    cleaned = skill_pattern.sub("", user_msg).strip()

    if cleaned:
        lines.append(f"Turn {idx} [user]: {cleaned}")


def _format_assistant_response(idx: int, response: str, lines: list):
    """Parse assistant response into reasoning and tool actions."""
    try:
        # Extract tool calls
        tools = _extract_tool_shorthand(response)

        # Extract reasoning: remove function_calls and function_results blocks
        reasoning = _extract_reasoning(response)

        if reasoning:
            lines.append(f"Turn {idx} [agent reasoning]: {reasoning}")
        if tools:
            lines.append(f"Turn {idx} [agent actions]: {tools}")

    except Exception:
        # Graceful fallback on any parsing error
        lines.append(f"Turn {idx} [parse warning]: {response[:500]}")


def _extract_reasoning(response: str) -> str:
    """Extract reasoning text (everything outside function_calls/function_results)."""
    # Remove function_results blocks
    text = re.sub(r'<function_results>.*?</function_results>', '', response, flags=re.DOTALL)
    # Remove function_calls blocks
    text = re.sub(r'<function_calls>.*?</function_calls>', '', text, flags=re.DOTALL)

    # If there are unclosed function_calls or function_results, handle gracefully
    if '<function_calls>' in text or '<function_results>' in text:
        raise ValueError("Malformed XML")

    return text.strip()


def _extract_tool_shorthand(response: str) -> str:
    """Extract tool invocations as shorthand like tool(target)."""
    # Find all invoke blocks
    invoke_pattern = re.compile(
        r'<invoke\s+name="([^"]+)">(.*?)</invoke>',
        re.DOTALL
    )
    matches = invoke_pattern.findall(response)

    if not matches:
        # Check if there's a partial/malformed invoke
        if '<invoke name=' in response and '</invoke>' not in response:
            raise ValueError("Malformed invoke block")
        return ""

    tools = []
    for tool_name, params_block in matches:
        target = _extract_target(params_block)
        if target:
            tools.append(f"{tool_name}({target})")
        else:
            tools.append(tool_name)

    return ", ".join(tools)


def _extract_target(params_block: str) -> str:
    """Extract the primary target parameter (path or command)."""
    # Try path first
    path_match = re.search(r'<parameter\s+name="path">([^<]+)</parameter>', params_block)
    if path_match:
        return path_match.group(1)

    # Try command
    cmd_match = re.search(r'<parameter\s+name="command">([^<]+)</parameter>', params_block)
    if cmd_match:
        return cmd_match.group(1)

    return ""


def _truncated_format(turns: list[dict]) -> str:
    """Re-format with truncated reasoning (200 chars max per turn)."""
    lines = []
    for turn in turns:
        idx = turn["turn_index"]
        user_msg = turn.get("user_message")
        assistant_resp = turn.get("assistant_response") or ""

        if user_msg:
            _format_user_message(idx, user_msg, lines)

        if assistant_resp.strip():
            try:
                tools = _extract_tool_shorthand(assistant_resp)
                reasoning = _extract_reasoning(assistant_resp)

                if reasoning:
                    truncated = reasoning[:200]
                    if len(reasoning) > 200:
                        truncated += " [truncated]"
                    lines.append(f"Turn {idx} [agent reasoning]: {truncated}")
                if tools:
                    lines.append(f"Turn {idx} [agent actions]: {tools}")
            except Exception:
                lines.append(f"Turn {idx} [parse warning]: {assistant_resp[:200]} [truncated]")

    return "\n".join(lines)
