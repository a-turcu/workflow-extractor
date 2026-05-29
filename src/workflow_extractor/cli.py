"""CLI entry point for workflow extraction."""
import argparse
import json
import os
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


def dissect_main(argv):
    """Entry point for the dissect subcommand."""
    parser = argparse.ArgumentParser(
        prog="workflow_extractor dissect",
        description="Generate dissection prompts for coding sessions",
    )
    parser.add_argument(
        "--db",
        default="~/.copilot/session-store.db",
        help="Path to session store database",
    )
    parser.add_argument(
        "--session",
        help="Dissect a single session by ID",
    )
    parser.add_argument(
        "--since",
        help="Only include sessions from this date (ISO format)",
    )
    parser.add_argument(
        "--project",
        help="Filter to sessions in this project directory",
    )
    parser.add_argument(
        "--output-dir",
        default="./dissections/prompts/",
        help="Directory to write prompt files",
    )
    parser.add_argument(
        "--dissections-dir",
        help="Directory where final dissections live (used to skip already-dissected sessions)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print prompts to stdout instead of writing files",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of sessions to dissect",
    )
    parser.add_argument(
        "--min-turns",
        type=int,
        default=3,
        help="Skip sessions with fewer than this many turns (default: 3)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing dissection files",
    )

    args = parser.parse_args(argv)

    from .dissect import dissect_session, dissect_all
    from .write_dissection import write_dissection, sanitize_filename

    def _already_dissected(session_id: str) -> bool:
        """Check if a final dissection already exists for this session."""
        if not args.dissections_dir or args.force:
            return False
        fname = sanitize_filename(session_id) + ".md"
        return os.path.exists(os.path.join(args.dissections_dir, fname))

    if args.session:
        if _already_dissected(args.session):
            print(f"Skipped (dissection exists): {args.session}", file=sys.stderr)
            print(json.dumps({"written": 0, "skipped": 1, "total": 1, "files": []}))
            sys.exit(0)
        prompt = dissect_session(args.db, args.session)
        if not prompt:
            print(f"No turns found for session: {args.session}", file=sys.stderr)
            sys.exit(1)
        if args.dry_run:
            print(prompt)
        else:
            path = write_dissection(prompt, args.session, args.output_dir, force=args.force)
            if path:
                print(f"Written: {path}")
            else:
                print(f"Skipped (already exists): {args.session}", file=sys.stderr)
    else:
        results = dissect_all(
            db_path=args.db,
            since=args.since,
            project=args.project,
            limit=args.limit,
            min_turns=args.min_turns,
        )
        if args.dry_run:
            for item in results:
                print(f"--- Session: {item['session_id']} ---")
                print(item["prompt"])
                print()
        else:
            written = 0
            skipped = 0
            for item in results:
                if _already_dissected(item["session_id"]):
                    skipped += 1
                    continue
                path = write_dissection(
                    item["prompt"], item["session_id"], args.output_dir, force=args.force
                )
                if path:
                    written += 1
                else:
                    skipped += 1
            # Print JSON manifest for agent consumption
            prompt_files = []
            for item in results:
                fname = sanitize_filename(item["session_id"]) + ".md"
                fpath = os.path.join(args.output_dir, fname)
                if os.path.exists(fpath):
                    prompt_files.append({"session_id": item["session_id"], "prompt_file": fpath})
            manifest = {"written": written, "skipped": skipped, "total": len(results), "files": prompt_files}
            print(json.dumps(manifest))

    sys.exit(0)


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]

    # Check if first positional arg is a subcommand
    if args and args[0] == "dissect":
        return dissect_main(args[1:])

    # Existing behavior
    parsed = parse_args(args)
    result = run_pipeline(parsed)

    if parsed.json:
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
