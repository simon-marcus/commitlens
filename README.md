# commitlens

A Python CLI that mines a local git repo's commit history and emits useful reports.

This repository is a **Symphony dogfooding exercise**: Simon wrote the
scaffolding (this README, `pyproject.toml`, `.gitignore`, the empty
`commitlens/` package, an empty test suite, and the Symphony workflow
config), then opened a series of GitHub issues describing each
feature. Symphony agents (Claude Code at first; Codex once that
adapter is wired through PRs) pick up issues from the project board
and implement them end-to-end, with a separate AI Review pass
gating each merge.

## What it does (planned)

```
$ commitlens authors                # per-author commit counts, churn, recency
$ commitlens hotspots --top 20      # files changed most often, ranked
$ commitlens cadence                # commits per day/week, gap detection
$ commitlens classify               # bucket by message convention (feat/fix/...)
$ commitlens cochange --min 3       # files that change together
$ commitlens summary                # one-screen dashboard combining the above
$ commitlens <any-cmd> --json       # machine-readable output
```

All commands run on the current directory's git repo (no clone, no
network).

## Design constraints

- **Pure Python stdlib + minimal third-party.** Argparse over click,
  `subprocess.run(["git", ...])` over a git library, `dataclasses`
  over pydantic. Easier for a fresh agent to keep coherent.
- **Read-only.** Never modifies the target repo.
- **Testable.** Each command has unit tests against fixture
  repositories (created via `git init` + scripted commits in
  `tests/conftest.py`). No mocking of `git` itself — tests run real
  git commands inside `tmp_path`.

## Status

See the GitHub Project board: https://github.com/users/simon-marcus/projects/...
(actual project number set during Symphony bootstrap). Issue states
flow Backlog → Ready → In Progress → AI Review → Review → Done.
