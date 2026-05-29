"""Build the pattern extraction prompt from dissection files."""
import os
import re


def load_dissections(dissections_dir: str) -> list[dict]:
    """Load all dissection .md files from a directory.

    Returns list of dicts with keys: session_id, title, category, flow, skeleton
    """
    dissections_dir = os.path.expanduser(dissections_dir)
    if not os.path.isdir(dissections_dir):
        return []

    results = []
    for fname in sorted(os.listdir(dissections_dir)):
        if not fname.endswith(".md"):
            continue
        # Skip prompts subdirectory artifacts
        fpath = os.path.join(dissections_dir, fname)
        if not os.path.isfile(fpath):
            continue

        session_id = fname.replace(".md", "")
        with open(fpath) as f:
            content = f.read()

        parsed = _parse_dissection(content, session_id)
        if parsed:
            results.append(parsed)

    return results


def _parse_dissection(content: str, session_id: str) -> dict | None:
    """Parse a dissection markdown file into structured fields."""
    lines = content.strip().split("\n")
    if not lines:
        return None

    # Title from first line
    title = lines[0].lstrip("# ").strip()
    if title.startswith("Session: "):
        title = title[len("Session: "):]

    category = ""
    flow = ""
    skeleton_lines = []
    in_skeleton = False

    for line in lines[1:]:
        stripped = line.strip()
        if stripped.startswith("**Category:**"):
            category = stripped.replace("**Category:**", "").strip()
        elif stripped.startswith("**Flow:**"):
            flow = stripped.replace("**Flow:**", "").strip()
        elif re.match(r"^##\s*(Session\s+)?Skeleton", stripped):
            in_skeleton = True
        elif in_skeleton and stripped.startswith("##"):
            in_skeleton = False
        elif in_skeleton and stripped:
            skeleton_lines.append(stripped)

    if not skeleton_lines:
        return None

    return {
        "session_id": session_id,
        "title": title,
        "category": category,
        "flow": flow,
        "skeleton": "\n".join(skeleton_lines),
    }


def build_patterns_prompt(dissections: list[dict]) -> str:
    """Build the full pattern extraction prompt from loaded dissections."""
    # Load template
    template = _load_template()

    # Build session section
    session_blocks = []
    for d in dissections:
        block = f"### {d['title']}\n"
        if d["category"]:
            block += f"Category: {d['category']}\n"
        if d["flow"]:
            block += f"Flow: {d['flow']}\n"
        block += f"\n{d['skeleton']}"
        session_blocks.append(block)

    return template + "\n".join(session_blocks)


def _load_template() -> str:
    """Load the prompt template from prompts/extract-patterns.md."""
    # Walk up from this file to find project root (contains SKILL.md)
    current = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        parent = os.path.dirname(current)
        if os.path.exists(os.path.join(parent, "SKILL.md")):
            template_path = os.path.join(parent, "prompts", "extract-patterns.md")
            if os.path.exists(template_path):
                with open(template_path) as f:
                    return f.read()
            break
        current = parent

    # Fallback — return minimal prompt
    return "# Pattern Extraction\n\nFind recurring 2-5 step interaction patterns across 3+ sessions.\n\n"
