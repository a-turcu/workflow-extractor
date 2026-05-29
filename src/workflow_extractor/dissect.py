"""Orchestration for session dissection."""
import sqlite3
import os
from datetime import datetime

from .format_turns import format_session_turns
from .dissect_prompt import build_dissect_prompt


def get_session_metadata(conn, session_id: str) -> dict:
    """Query session metadata from the database."""
    # Get session info
    session = conn.execute(
        "SELECT cwd, branch, created_at, updated_at FROM sessions WHERE id = ?",
        (session_id,)
    ).fetchone()

    if not session:
        return {}

    # Calculate duration
    duration = _calc_duration(session["created_at"], session["updated_at"])
    project = _extract_project(session["cwd"])

    # Get turn count
    turn_count = conn.execute(
        "SELECT COUNT(*) FROM turns WHERE session_id = ?", (session_id,)
    ).fetchone()[0]

    # Get files
    files = conn.execute(
        "SELECT file_path, tool_name FROM session_files WHERE session_id = ?",
        (session_id,)
    ).fetchall()
    files_edited = [f["file_path"] for f in files if f["tool_name"] == "edit"]
    files_created = [f["file_path"] for f in files if f["tool_name"] == "create"]

    # Get commits
    refs = conn.execute(
        "SELECT ref_value FROM session_refs WHERE session_id = ? AND ref_type = 'commit'",
        (session_id,)
    ).fetchall()
    commits = [r["ref_value"] for r in refs]

    # Detect skills/agents from turns (reuse existing patterns module)
    from .patterns import detect_skills, detect_agents
    all_text = ""
    turns = conn.execute(
        "SELECT user_message, assistant_response FROM turns WHERE session_id = ?",
        (session_id,)
    ).fetchall()
    for t in turns:
        all_text += (t["user_message"] or "") + " " + (t["assistant_response"] or "") + " "

    skills = detect_skills(all_text)
    agents = detect_agents(all_text)

    return {
        "project": project,
        "branch": session["branch"] or "unknown",
        "duration_minutes": duration,
        "turn_count": turn_count,
        "files_edited": files_edited,
        "files_created": files_created,
        "commits": commits,
        "skills_used": skills,
        "agents_used": agents,
    }


def get_session_turns(conn, session_id: str) -> list[dict]:
    """Fetch ordered turns for a session."""
    rows = conn.execute(
        "SELECT turn_index, user_message, assistant_response FROM turns WHERE session_id = ? ORDER BY turn_index",
        (session_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def dissect_session(db_path: str, session_id: str) -> str:
    """Generate a dissection prompt for a single session."""
    db_path = os.path.expanduser(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    turns = get_session_turns(conn, session_id)
    metadata = get_session_metadata(conn, session_id)
    conn.close()

    if not turns:
        return ""

    formatted = format_session_turns(turns)
    return build_dissect_prompt(formatted, metadata)


def dissect_all(db_path: str, since: str | None = None, project: str | None = None, limit: int | None = None, min_turns: int = 5) -> list[dict]:
    """Generate dissection prompts for all matching sessions."""
    db_path = os.path.expanduser(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = """SELECT s.id FROM sessions s
               WHERE (SELECT COUNT(*) FROM turns t WHERE t.session_id = s.id) >= ?"""
    params = [min_turns]

    if since:
        query += " AND s.created_at >= ?"
        params.append(since)
    if project:
        query += " AND s.cwd LIKE ?"
        params.append(f"%{project}%")

    query += " ORDER BY s.created_at"
    if limit:
        query += " LIMIT ?"
        params.append(limit)

    sessions = conn.execute(query, params).fetchall()

    results = []
    for session in sessions:
        sid = session["id"]
        turns = get_session_turns(conn, sid)
        metadata = get_session_metadata(conn, sid)

        if not turns:
            continue

        formatted = format_session_turns(turns)
        prompt = build_dissect_prompt(formatted, metadata)
        results.append({"session_id": sid, "prompt": prompt})

    conn.close()
    return results


def _calc_duration(created_at, updated_at):
    if not created_at or not updated_at:
        return 0
    try:
        created = created_at.replace("Z", "").split(".")[0]
        updated = updated_at.replace("Z", "").split(".")[0]
        start = datetime.strptime(created, "%Y-%m-%dT%H:%M:%S")
        end = datetime.strptime(updated, "%Y-%m-%dT%H:%M:%S")
        return max(0, int((end - start).total_seconds() / 60))
    except (ValueError, TypeError):
        return 0


def _extract_project(cwd):
    if not cwd:
        return "unknown"
    parts = cwd.rstrip("/").split("/")
    clean = [p for p in parts if p != ".worktrees"]
    return clean[-1] if clean else "unknown"
