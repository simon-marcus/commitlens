"""commitlens — mine git history for useful reports.

Entry point: `commitlens` CLI (see `commitlens.cli:main`).

Each subcommand lives in its own module under this package and exposes
a `run(args, *, repo_root)` function returning a serializable dict.
The CLI dispatcher in `cli.py` formats the dict for human or JSON
output based on `--json`.
"""

__version__ = "0.0.1"
