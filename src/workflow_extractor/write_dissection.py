"""Write LLM-produced dissection markdown to files."""
import os
import re


def sanitize_filename(session_id: str) -> str:
    """Sanitize session ID for use as a filename."""
    result = re.sub(r'[^a-zA-Z0-9_-]', '-', session_id)
    result = re.sub(r'-+', '-', result)
    result = result.strip('-')
    if not result:
        return "unknown"
    return result


def write_dissection(content: str, session_id: str, output_dir: str, force: bool = False) -> str:
    """Write dissection content to a markdown file. Returns the file path written."""
    os.makedirs(output_dir, exist_ok=True)
    filename = sanitize_filename(session_id) + ".md"
    filepath = os.path.join(output_dir, filename)
    if os.path.exists(filepath) and not force:
        return ""
    with open(filepath, 'w') as f:
        f.write(content)
    return filepath
