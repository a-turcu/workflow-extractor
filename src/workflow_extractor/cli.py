"""CLI entry point for workflow extraction."""
import argparse
import json
import os
import sys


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


def patterns_main(argv):
    """Entry point for the patterns subcommand."""
    parser = argparse.ArgumentParser(
        prog="workflow_extractor patterns",
        description="Extract recurring patterns from session dissections",
    )
    parser.add_argument(
        "--dissections-dir",
        default="./dissections/",
        help="Directory containing dissection .md files",
    )
    parser.add_argument(
        "--output-dir",
        default="./workflows/",
        help="Directory to write pattern prompt and results",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the prompt to stdout instead of writing a file",
    )

    args = parser.parse_args(argv)

    from .patterns_prompt import load_dissections, build_patterns_prompt

    dissections = load_dissections(args.dissections_dir)
    if not dissections:
        print(f"No dissections found in: {args.dissections_dir}", file=sys.stderr)
        sys.exit(1)

    prompt = build_patterns_prompt(dissections)

    if args.dry_run:
        print(prompt)
    else:
        os.makedirs(args.output_dir, exist_ok=True)
        prompt_path = os.path.join(args.output_dir, "_patterns_prompt.md")
        with open(prompt_path, "w") as f:
            f.write(prompt)
        manifest = {
            "dissections_count": len(dissections),
            "prompt_file": os.path.abspath(prompt_path),
            "output_dir": os.path.abspath(args.output_dir),
        }
        print(json.dumps(manifest))

    sys.exit(0)


def candidates_main(argv):
    """Entry point for the candidates subcommand."""
    parser = argparse.ArgumentParser(
        prog="workflow_extractor candidates",
        description="Annotate pattern files with skill-candidate flags",
    )
    parser.add_argument(
        "--patterns-dir",
        default="./workflows/",
        help="Directory containing pattern .md files",
    )
    parser.add_argument(
        "--skills-dir",
        action="append",
        default=None,
        help="Directory to scan for local skills (repeatable). Default: ~/.agents/skills",
    )
    parser.add_argument(
        "--no-ecosystem",
        action="store_true",
        help="Skip ecosystem search (faster, offline)",
    )

    args = parser.parse_args(argv)

    from .skill_candidate import annotate_pattern_file

    patterns_dir = os.path.expanduser(args.patterns_dir)
    if not os.path.isdir(patterns_dir):
        print(f"No patterns directory found: {patterns_dir}", file=sys.stderr)
        sys.exit(1)

    results = []
    for fname in sorted(os.listdir(patterns_dir)):
        if not fname.endswith(".md") or fname.startswith("_") or fname == "patterns.md":
            continue
        fpath = os.path.join(patterns_dir, fname)
        result = annotate_pattern_file(
            fpath,
            local_skills_dirs=args.skills_dir,
            search_ecosystem_flag=not args.no_ecosystem,
        )
        if result:
            results.append({
                "file": fname,
                "pattern": result.pattern_name,
                "frequency": result.frequency,
                "local_match": result.local_match,
                "ecosystem_match": result.ecosystem_match,
                "candidate": result.local_match is None and result.ecosystem_match is None and result.frequency >= 3,
            })

    print(json.dumps({"annotated": len(results), "patterns": results}))
    sys.exit(0)


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]

    if args and args[0] == "dissect":
        return dissect_main(args[1:])
    if args and args[0] == "patterns":
        return patterns_main(args[1:])
    if args and args[0] == "candidates":
        return candidates_main(args[1:])

    print(
        "usage: workflow_extractor {dissect,patterns,candidates} [options]\n"
        "  dissect     Generate dissection prompts for coding sessions\n"
        "  patterns    Extract recurring patterns from session dissections\n"
        "  candidates  Annotate pattern files with skill-candidate flags",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
