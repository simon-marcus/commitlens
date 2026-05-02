"""Smoke tests for the CLI dispatcher itself. Subcommand-specific
tests live in test_<command>.py modules."""

from __future__ import annotations

import json

from commitlens.cli import build_parser


def test_build_parser_returns_argument_parser():
    parser = build_parser()
    assert parser.prog == "commitlens"


def test_no_subcommand_exits_with_usage(capsys):
    """With no subcommands registered yet, argparse should reject the
    bare invocation. Once subcommands exist, this test stays useful as
    a guard against accidentally making `command` optional."""

    import pytest

    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args([])
