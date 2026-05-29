"""Step 1: Extract session fingerprints from the session store."""
import sqlite3
import os
from datetime import datetime

from .patterns import detect_skills, detect_agents, detect_tools, count_tools


def extract_sessions(
    db_path: str,
    since: str | None = None,
    project: str | None = None,
) -> list[dict]:
    """Extract fingerprints for all sessions in the store."""
    db_path = os.path.expanduser(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = "SELECT id, cwd, branch, summary, created_at, updated_at FROM sessions WHERE 1=1"
    params = []

    if since:
        query += " AND created_at >= ?"
        params.append(since)
    if project:
        query += " AND cwd LIKE ?"
        params.append(f"%{project}%")

    query += " ORDER BY created_at"
    sessions = conn.execute(query, params).fetchall()
    results = []

    for session in sessions:
        sid = session["id"]

        turns = conn.execute(
            "SELECT turn_index, user_message, assistant_response FROM turns WHERE session_id = ? ORDER BY turn_index",
            (sid,),
        ).fetchall()

        files = conn.execute(
            "SELECT file_path, tool_name FROM session_files WHERE session_id = ?",
            (sid,),
        ).fetchall()

        refs = conn.execute(
            "SELECT ref_type, ref_value FROM session_refs WHERE session_id = ?",
            (sid,),
        ).fetchall()

        # Aggregate text for pattern detection
        all_assistant_text = " ".join(t["assistant_response"] or "" for t in turns)
        all_text = all_assistant_text + " " + " ".join(t["user_message"] or "" for t in turns)

        skills = detect_skills(all_text)
        agents = detect_agents(all_assistant_text)
        tools = count_tools(all_assistant_text)

        sorted_tools = sorted(tools.items(), key=lambda x: x[1], reverse=True)
        dominant_tools = [t[0] for t in sorted_tools[:3]]

        duration = _calc_duration(session["created_at"], session["updated_at"])
        project_name = _extract_project(session["cwd"])

        user_messages = [
            t["user_message"]
            for t in turns
            if t["user_message"] and not t["user_message"].startswith("<skill-context")
        ]

        files_created = sum(1 for f in files if f["tool_name"] == "create")
        files_edited = sum(1 for f in files if f["tool_name"] == "edit")
        commits = sum(1 for r in refs if r["ref_type"] == "commit")

        extensions = sorted(set(
            os.path.splitext(f["file_path"])[1]
            for f in files
            if os.path.splitext(f["file_path"])[1]
        ))

        results.append({
            "session_id": sid,
            "created_at": session["created_at"],
            "duration_minutes": duration,
            "project": project_name,
            "branch": session["branch"],
            "turn_count": len(turns),
            "user_messages": user_messages,
            "files_edited": files_edited,
            "files_created": files_created,
            "file_extensions": extensions,
            "commits": commits,
            "skills_used": skills,
            "agents_used": agents,
            "dominant_tools": dominant_tools,
        })

    conn.close()
    return results


def _calc_duration(created_at: str | None, updated_at: str | None) -> int:
    """Calculate session duration in minutes from timestamps."""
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


def _extract_project(cwd: str | None) -> str:
    """Extract project name from working directory path."""
    if not cwd:
        return "unknown"
    parts = cwd.rstrip("/").split("/")
    clean = [p for p in parts if p != ".worktrees"]
    return clean[-1] if clean else "unknown"
