"""Step 2: Group sessions into workflow clusters by skill/agent combination."""
from collections import defaultdict


def group_sessions(sessions: list[dict], min_cluster: int = 3) -> list[dict]:
    """Cluster sessions by (skills_used, agents_used) tuple."""
    if not sessions:
        return []

    clusters = defaultdict(list)
    for session in sessions:
        key = (tuple(sorted(session["skills_used"])), tuple(sorted(session["agents_used"])))
        clusters[key].append(session)

    results = []
    for key, cluster_sessions in clusters.items():
        if len(cluster_sessions) < min_cluster:
            continue
        results.append({
            "key": key,
            "sessions": cluster_sessions,
            "aggregate": _compute_aggregate(cluster_sessions),
        })

    results.sort(key=lambda x: x["aggregate"]["session_count"], reverse=True)
    return results


def _compute_aggregate(sessions: list[dict]) -> dict:
    """Compute aggregate statistics for a cluster."""
    n = len(sessions)
    durations = [s["duration_minutes"] for s in sessions]
    turn_counts = [s["turn_count"] for s in sessions]
    files_touched = [s["files_edited"] + s["files_created"] for s in sessions]
    commits = [s["commits"] for s in sessions]
    projects = sorted(set(s["project"] for s in sessions))
    dates = sorted(s["created_at"] for s in sessions if s["created_at"])
    date_range = (dates[0][:10], dates[-1][:10]) if dates else ("unknown", "unknown")
    sessions_with_commits = sum(1 for c in commits if c > 0)

    return {
        "session_count": n,
        "avg_duration": round(sum(durations) / n) if n else 0,
        "avg_turns": round(sum(turn_counts) / n, 1) if n else 0,
        "avg_files_touched": round(sum(files_touched) / n, 1) if n else 0,
        "total_commits": sum(commits),
        "sessions_with_commits": sessions_with_commits,
        "projects": projects,
        "date_range": date_range,
    }
