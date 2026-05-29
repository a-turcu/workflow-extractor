"""CLI entry point for workflow extraction."""
import argparse
import json
import sys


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
        help="Output structured JSON instead of markdown files",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    print(json.dumps({"status": "not_implemented"}))
    sys.exit(0)


if __name__ == "__main__":
    main()
