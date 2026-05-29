"""CLI entry point for workflow extraction."""
import argparse
import json
import sys

from .extract import extract_sessions
from .group import group_sessions


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Extract recurring workflow patterns from Copilot CLI session store"
    )
    parser.add_argument(
        "--db",
        default="~/.copilot/session-store.db",
        help="Path to session store database",
    )
    parser.add_argument(
        "--output-dir",
        default="./workflows",
        help="Directory to write workflow .md files",
    )
    parser.add_argument(
        "--min-cluster",
        type=int,
        default=3,
        help="Minimum sessions to form a workflow pattern",
    )
    parser.add_argument(
        "--since",
        help="Only analyze sessions from this date (ISO format)",
    )
    parser.add_argument(
        "--project",
        help="Filter to sessions in this project directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON (for LLM consumption)",
    )
    return parser.parse_args(argv)


def run_pipeline(args) -> dict:
    """Run the extraction and grouping pipeline."""
    sessions = extract_sessions(
        db_path=args.db,
        since=args.since,
        project=args.project,
    )

    clusters = group_sessions(sessions, min_cluster=args.min_cluster)

    output_clusters = []
    for cluster in clusters:
        skills = list(cluster["key"][0])
        agents = list(cluster["key"][1])

        all_user_messages = {}
        for s in cluster["sessions"]:
            all_user_messages[s["session_id"]] = {
                "project": s["project"],
                "branch": s["branch"],
                "duration_minutes": s["duration_minutes"],
                "turn_count": s["turn_count"],
                "messages": s["user_messages"],
            }

        output_clusters.append({
            "skills": skills,
            "agents": agents,
            "session_count": cluster["aggregate"]["session_count"],
            "aggregate": cluster["aggregate"],
            "user_messages": all_user_messages,
        })

    return {"clusters": output_clusters, "total_sessions_analyzed": len(sessions)}


def main(argv=None):
    args = parse_args(argv)
    result = run_pipeline(args)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(f"Analyzed {result['total_sessions_analyzed']} sessions")
        print(f"Found {len(result['clusters'])} workflow patterns")
        for i, cluster in enumerate(result["clusters"], 1):
            skills = ", ".join(cluster["skills"]) or "(none)"
            agents = ", ".join(cluster["agents"]) or "(none)"
            print(f"  {i}. Skills: [{skills}] + Agents: [{agents}] ({cluster['session_count']} sessions)")

    sys.exit(0)


if __name__ == "__main__":
    main()
