"""Command-line interface for unitree-bpm-lint."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .linter import build_demo_timeline, lint_timeline, load_timeline_file
from .profiles import H2_BLOCKED_NAMES, SHOW_PROFILES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-bpm-lint",
        description="Zero-dependency 50 Hz Unitree G1/R1 choreography BPM timeline & stage clearance linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    allowed_profiles = sorted(list(SHOW_PROFILES.keys()) + sorted(H2_BLOCKED_NAMES))

    p_lint = sub.add_parser("lint", help="Lint an exported JSON or CSV choreography timeline.")
    p_lint.add_argument("--input", required=True, help="Timeline JSON or CSV file path.")
    p_lint.add_argument("--profile", choices=allowed_profiles, default=None)
    p_lint.add_argument("--bpm", type=float, default=None)
    p_lint.add_argument("--strict", action="store_true", help="Exit code 2 on WARN status.")
    p_lint.add_argument("--format", choices=["text", "json"], default="text")
    p_lint.add_argument("--out", help="Write report output to a file path.")

    p_demo = sub.add_parser("demo", help="Run a built-in 2-robot 120 BPM 50 Hz lint demo.")
    p_demo.add_argument("--profile", choices=sorted(SHOW_PROFILES.keys()), default="g1-29dof")
    p_demo.add_argument("--bpm", type=float, default=120.0)
    p_demo.add_argument("--format", choices=["text", "json"], default="text")
    p_demo.add_argument("--out", help="Write demo output to a file path.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "demo":
        rep = lint_timeline(build_demo_timeline(args.profile, bpm=args.bpm))
    else:
        payload = load_timeline_file(args.input)
        rep = lint_timeline(payload, profile_override=args.profile, bpm_override=args.bpm)

    rendered = json.dumps(rep.to_dict(), indent=2) if args.format == "json" else rep.to_text()
    if args.out:
        Path(args.out).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    if rep.status == "REJECT":
        return 1
    if rep.status == "WARN" and getattr(args, "strict", False):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
