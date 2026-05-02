"""Shared fixtures for commitlens tests.

The big one: `git_repo`, which produces a real-but-tiny git repo in
`tmp_path` populated with scripted commits. Tests run real `git`
subprocesses against it — no mocking — so they exercise the same
code path production runs do.

Subcommands that need a richer fixture (e.g. multi-author history)
can compose their own fixture on top of `git_repo`.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass
class GitRepo:
    """Tiny handle for a fixture git repo with helpers for adding
    commits as named authors."""

    root: Path

    def commit(
        self,
        message: str,
        *,
        author: str = "Alice <alice@example.com>",
        files: dict[str, str] | None = None,
        date: str | None = None,
    ) -> None:
        """Stage `files` and commit with `message`, optionally
        impersonating `author` (format `Name <email>`).

        `date` is an ISO timestamp passed via GIT_AUTHOR_DATE +
        GIT_COMMITTER_DATE so cadence tests can craft a known
        timeline.
        """

        files = files or {"_filler.txt": message}
        for rel, content in files.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        env_overlay: dict[str, str] = {}
        if date:
            env_overlay["GIT_AUTHOR_DATE"] = date
            env_overlay["GIT_COMMITTER_DATE"] = date
        # `--author` lets us forge author identity per commit while
        # keeping the configured user.email for committer.
        self._git(["add", "-A"])
        self._git(
            ["commit", "-q", "-m", message, f"--author={author}"],
            env_overlay=env_overlay,
        )

    def _git(self, args: list[str], *, env_overlay: dict[str, str] | None = None) -> None:
        import os

        env = dict(os.environ)
        env.update(env_overlay or {})
        subprocess.run(["git", *args], cwd=self.root, check=True, env=env, capture_output=True)


@pytest.fixture
def git_repo(tmp_path: Path) -> GitRepo:
    """A fresh empty git repo. Tests add commits via `repo.commit(...)`."""

    root = tmp_path / "fixture-repo"
    root.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "tests@commitlens"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "tests"], cwd=root, check=True)
    subprocess.run(["git", "config", "commit.gpgsign", "false"], cwd=root, check=True)
    return GitRepo(root=root)
