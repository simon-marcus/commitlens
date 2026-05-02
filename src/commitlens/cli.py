"""Top-level CLI dispatcher for commitlens.

Subcommands register themselves in `SUBCOMMANDS`. Each subcommand
implements `run(args, *, repo_root) -> dict` and lives in its own
module. The dispatcher handles `--json` output formatting and
locating the target git repo (current directory by default).

Symphony agents extending this CLI: add your subcommand by:
  1. Creating `src/commitlens/<command>.py` with `run(args, *, repo_root)`
     and `register(subparsers)` (see existing modules for the shape).
  2. Importing it below in `_register_subcommands` and adding it to
     `SUBCOMMANDS`.
  3. Adding tests under `tests/test_<command>.py` against fixture
     repositories from `tests/conftest.py`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


SUBCOMMANDS: dict[str, "Subcommand"] = {}


class Subcommand:
    """Tiny protocol-shape for a registered subcommand."""

    name: str
    help: str

    def register(self, subparsers: argparse._SubParsersAction) -> None:
        """Add a parser for this subcommand to the top-level subparsers."""

        raise NotImplementedError

    def run(self, args: argparse.Namespace, *, repo_root: Path) -> dict:
        """Execute and return a serializable result dict."""

        raise NotImplementedError


def _register_subcommands() -> None:
    """Import-and-register the subcommands available in this build.

    Symphony issues add new subcommands by appending imports here. The
    function is idempotent — calling it twice is harmless.
    """

    # Import order is the order subcommands appear in --help.
    # (Issues will populate this list.)
    pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="commitlens",
        description="Mine your git history for hotspots, cadence, "
                    "authorship, and co-change patterns.",
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Path to the git repo (default: current directory)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of a formatted report",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    _register_subcommands()
    for cmd in SUBCOMMANDS.values():
        cmd.register(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cmd = SUBCOMMANDS.get(args.command)
    if cmd is None:
        parser.print_help(sys.stderr)
        return 2
    repo_root = args.repo.resolve()
    if not (repo_root / ".git").exists():
        print(f"error: not a git repo: {repo_root}", file=sys.stderr)
        return 2
    result = cmd.run(args, repo_root=repo_root)
    if args.json:
        json.dump(result, sys.stdout, indent=2, default=str)
        sys.stdout.write("\n")
    else:
        # Each subcommand provides its own human renderer via the
        # `_render` key in its result dict (a string), or falls back
        # to a JSON dump for now.
        rendered = result.get("_render") if isinstance(result, dict) else None
        if isinstance(rendered, str):
            sys.stdout.write(rendered)
            if not rendered.endswith("\n"):
                sys.stdout.write("\n")
        else:
            json.dump(result, sys.stdout, indent=2, default=str)
            sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
