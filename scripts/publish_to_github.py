#!/usr/bin/env python3
"""Publish the latest mock queue changes to GitHub.

This thin wrapper records changes made inside the mock data folders and pushes
those updates to the default branch. It is intentionally lightweight so the
mock portal can be refreshed from automated scripts or local development.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATHS = ["data", "docs", "scripts"]


def run(command: list[str]) -> None:
    """Run a command, streaming output, and raise if it fails."""
    result = subprocess.run(command, cwd=ROOT, text=True)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def ensure_git() -> None:
    """Fail fast when git is not available."""
    if shutil.which("git") is None:
        raise SystemExit("git is required to publish updates")


def stage_paths(paths: list[str]) -> None:
    for path in paths:
        run(["git", "add", path])


def publish(commit_message: str, paths: list[str], remote: str, branch: str) -> None:
    ensure_git()
    stage_paths(paths)
    run(["git", "status"])
    run(["git", "commit", "-m", commit_message])
    run(["git", "push", remote, branch])


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-m",
        "--message",
        default="Update mock queue",
        help="Commit message to use when publishing",
    )
    parser.add_argument(
        "-p",
        "--path",
        dest="paths",
        action="append",
        default=None,
        help="Path to stage (can be given multiple times). Defaults to data/docs/scripts",
    )
    parser.add_argument(
        "-r",
        "--remote",
        default="origin",
        help="Git remote to push to (default: origin)",
    )
    parser.add_argument(
        "-b",
        "--branch",
        default="main",
        help="Git branch to push to (default: main)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv or sys.argv[1:])
    paths = args.paths or DEFAULT_PATHS
    publish(args.message, paths, args.remote, args.branch)


if __name__ == "__main__":
    main()
