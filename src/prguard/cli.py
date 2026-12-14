"""Command-line interface for prguard."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from prguard import __version__
from prguard.analyzer import RISK_RANK, analyze_diff, run_git_diff
from prguard.auditor import audit_repository
from prguard.formatter import (
    format_analysis_json,
    format_analysis_markdown,
    format_analysis_text,
    format_audit_json,
    format_audit_markdown,
    format_audit_text,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prguard",
        description="PR risk analyzer and OSS release readiness gatekeeper.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # analyze subcommand
    analyze_p = subparsers.add_parser(
        "analyze", help="Analyze a unified git diff for PR risk signals."
    )
    source_group = analyze_p.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--diff-file", type=Path, help="Path to a unified diff file."
    )
    source_group.add_argument(
        "--git-range",
        type=str,
        help="Git revision range to diff (e.g. origin/main...HEAD).",
    )
    source_group.add_argument(
        "--stdin", action="store_true", help="Read unified diff from stdin."
    )
    analyze_p.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Repository path when using --git-range (default: current dir).",
    )
    analyze_p.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text).",
    )
    analyze_p.add_argument(
        "--fail-on",
        choices=["medium", "high", "critical"],
        default=None,
        help="Exit with code 1 if risk level reaches or exceeds this threshold.",
    )

    # audit subcommand
    audit_p = subparsers.add_parser(
        "audit", help="Audit a repository for open-source readiness."
    )
    audit_p.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=Path("."),
        help="Path to the repository (default: current dir).",
    )
    audit_p.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text).",
    )
    audit_p.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any check fails.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        if args.diff_file is not None:
            diff_text = args.diff_file.read_text(encoding="utf-8")
        elif args.git_range is not None:
            diff_text = run_git_diff(args.repo, args.git_range)
        else:
            diff_text = sys.stdin.read()

        report = analyze_diff(diff_text)
        if args.format == "json":
            print(format_analysis_json(report))
        elif args.format == "markdown":
            print(format_analysis_markdown(report))
        else:
            print(format_analysis_text(report))

        if args.fail_on and RISK_RANK[report.risk_level] >= RISK_RANK[args.fail_on]:
            return 1
        return 0

    if args.command == "audit":
        report = audit_repository(args.path)
        if args.format == "json":
            print(format_audit_json(report))
        elif args.format == "markdown":
            print(format_audit_markdown(report))
        else:
            print(format_audit_text(report))

        if args.strict and report.failures > 0:
            return 1
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
