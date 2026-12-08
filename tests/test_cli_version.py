"""Regression tests for redup and redup-mcp --version entry points."""

from __future__ import annotations

from typer.testing import CliRunner

from redup import __version__, mcp_server
from redup.cli_app.main import app


def test_redup_cli_version_flag() -> None:
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0
    assert f"redup {__version__}" in result.stdout


def test_redup_mcp_version_flag(capsys) -> None:
    mcp_server.run_server(["--version"])
    out = capsys.readouterr().out
    assert f"redup-mcp {__version__}" in out
