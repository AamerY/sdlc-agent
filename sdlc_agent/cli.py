"""Command-line interface for the SDLC Agent."""

from __future__ import annotations

import argparse
import sys

from .commit import validate_commit_message
from .diff_parser import parse_diff
from .report import render_pr_description, render_report
from .rules import analyze


def _read_diff(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sdlc-agent", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser("analyze", help="Analyze a unified diff")
    p_analyze.add_argument("diff", help="Diff file path, or - for stdin")
    p_analyze.add_argument(
        "--fail-on", choices=["low", "medium", "high"], default="high",
        help="Exit non-zero when risk reaches this level (default: high)",
    )

    p_pr = sub.add_parser("pr-description", help="Draft a PR description from a diff")
    p_pr.add_argument("diff", help="Diff file path, or - for stdin")
    p_pr.add_argument("--title", default="", help="PR title")

    p_commit = sub.add_parser("check-commit", help="Validate a commit message")
    p_commit.add_argument("message")

    args = parser.parse_args(argv)

    if args.command == "check-commit":
        ok, message = validate_commit_message(args.message)
        print(message)
        return 0 if ok else 1

    analysis = analyze(parse_diff(_read_diff(args.diff)))

    if args.command == "pr-description":
        print(render_pr_description(analysis, title=args.title))
        return 0

    print(render_report(analysis))
    order = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    return 1 if order[analysis.risk_level] >= order[args.fail_on.upper()] else 0


if __name__ == "__main__":
    raise SystemExit(main())
