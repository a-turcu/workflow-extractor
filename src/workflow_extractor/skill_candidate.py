"""Skill candidate detection for workflow patterns."""
import os
import re
import subprocess
import json
from dataclasses import dataclass, field


@dataclass
class CandidateResult:
    pattern_name: str
    frequency: int
    total: int
    local_match: str | None          # name of matching local skill, or None
    ecosystem_match: dict | None     # {"name": ..., "install": ...} or None


def slugify_pattern_name(name: str) -> str:
    """Convert a pattern name to a filename-safe slug."""
    # Replace arrows and slashes with hyphens
    slug = re.sub(r'[→/\\]', '-', name)
    # Lowercase
    slug = slug.lower()
    # Replace any non-alphanumeric (except hyphens) with hyphens
    slug = re.sub(r'[^a-z0-9-]', '-', slug)
    # Collapse multiple hyphens
    slug = re.sub(r'-+', '-', slug)
    # Strip leading/trailing hyphens
    return slug.strip('-')


def extract_pattern_name(content: str) -> str | None:
    """Extract pattern name from a pattern .md file."""
    m = re.search(r'^#\s+Pattern:\s+(.+)$', content, re.MULTILINE)
    if m:
        return m.group(1).strip()
    return None


def extract_frequency(content: str) -> tuple[int, int]:
    """Extract (count, total) from '**Frequency:** N/M sessions' line."""
    m = re.search(r'\*\*Frequency:\*\*\s*(\d+)/(\d+)', content)
    if m:
        return int(m.group(1)), int(m.group(2))
    return 0, 0


def scan_local_skills(skills_dir: str) -> list[str]:
    """Return list of skill names found in skills_dir (directories with SKILL.md)."""
    skills_dir = os.path.expanduser(skills_dir)
    if not os.path.isdir(skills_dir):
        return []
    names = []
    for entry in os.listdir(skills_dir):
        skill_md = os.path.join(skills_dir, entry, "SKILL.md")
        if os.path.isfile(skill_md):
            names.append(entry)
    return names


def _fuzzy_match(pattern_name: str, skill_names: list[str]) -> str | None:
    """Simple keyword overlap check between pattern name and skill names."""
    pattern_words = set(re.findall(r'[a-z]+', pattern_name.lower()))
    # Remove very common words
    stop = {'and', 'or', 'the', 'a', 'an', 'to', 'from', 'with', 'for', 'in', 'of'}
    pattern_words -= stop
    if not pattern_words:
        return None
    best = None
    best_score = 0
    for name in skill_names:
        name_words = set(re.findall(r'[a-z]+', name.lower()))
        overlap = len(pattern_words & name_words)
        if overlap > best_score:
            best_score = overlap
            best = name
    # Require at least 2 overlapping keywords to consider a match
    return best if best_score >= 2 else None


def search_ecosystem(pattern_name: str) -> dict | None:
    """Search skills.sh ecosystem via `npx skills find`. Returns match dict or None."""
    # Use top 3 keywords from pattern name as query
    words = [w for w in re.findall(r'[a-z]+', pattern_name.lower())
             if len(w) > 3][:3]
    if not words:
        return None
    query = ' '.join(words)
    try:
        result = subprocess.run(
            ['npx', '--yes', 'skills', 'find', query],
            capture_output=True, text=True, timeout=15
        )
        output = result.stdout + result.stderr
        # Look for an install command in the output
        m = re.search(r'npx skills add\s+(\S+)', output)
        if m:
            install_cmd = f"npx skills add {m.group(1)}"
            skill_pkg = m.group(1)
            skill_name = skill_pkg.split('/')[-1].split('@')[-1] if '/' in skill_pkg else skill_pkg
            return {"name": skill_name, "install": install_cmd}
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    return None


def build_candidate_section(result: CandidateResult) -> str:
    """Build the markdown section to append to a pattern file."""
    lines = ["", "---", "", "## Skill Candidate", ""]

    if result.local_match:
        lines.append(f"**Status:** ⚠️ Skill already installed locally")
        lines.append(f"**Reasoning:** {result.frequency}/{result.total} sessions — already covered by `{result.local_match}`")
        lines.append(f"**Existing skill:** `{result.local_match}` (already installed)")
    elif result.ecosystem_match:
        lines.append(f"**Status:** 🔍 Skill exists in ecosystem")
        lines.append(f"**Reasoning:** {result.frequency}/{result.total} sessions — a skill already covers this pattern")
        lines.append(f"**Existing skill:** `{result.ecosystem_match['install']}`")
    else:
        status = "✅ Candidate" if result.frequency >= 3 else "➖ Low frequency (not a candidate)"
        lines.append(f"**Status:** {status}")
        lines.append(f"**Reasoning:** {result.frequency}/{result.total} sessions, no local or ecosystem skill found")
        if result.frequency >= 3:
            lines.append(f"**To generate a skill:** tell the agent \"generate skill from {result.pattern_name}\"")

    return "\n".join(lines) + "\n"


def annotate_pattern_file(
    pattern_path: str,
    local_skills_dirs: list[str] | None = None,
    search_ecosystem_flag: bool = True,
) -> CandidateResult | None:
    """Read a pattern file, detect candidates, append section. Returns result or None if already annotated."""
    with open(pattern_path) as f:
        content = f.read()

    name = extract_pattern_name(content)
    if not name:
        return None

    freq, total = extract_frequency(content)

    # Skip if already annotated
    if "## Skill Candidate" in content:
        return None

    # Local scan
    dirs = local_skills_dirs or [
        os.path.expanduser("~/.agents/skills"),
    ]
    all_local = []
    for d in dirs:
        all_local.extend(scan_local_skills(d))

    local_match = _fuzzy_match(name, all_local)

    # Ecosystem search
    ecosystem_match = None
    if search_ecosystem_flag and not local_match:
        ecosystem_match = search_ecosystem(name)

    result = CandidateResult(
        pattern_name=name,
        frequency=freq,
        total=total,
        local_match=local_match,
        ecosystem_match=ecosystem_match,
    )

    section = build_candidate_section(result)
    with open(pattern_path, 'a') as f:
        f.write(section)

    return result
