import json
import shlex

import pytest
from typer.testing import CliRunner

from redup.cli_app import ask
from redup.cli_app.main import app


CASES = [
    ("Znajdź duplikaty w src", ["redup", "scan", "src", "--format", "json", "--no-semantic"]),
    ("please scan duplicates in a path?", ["redup", "scan", "a path", "--format", "json", "--no-semantic"]),
    ("zaplanuj refaktoryzację w .", ["redup", "tasks", ".", "--dry-run"]),
    ("show refactoring plan in O'Brien", ["redup", "tasks", "O'Brien", "--dry-run"]),
]


@pytest.mark.parametrize("prompt, argv", CASES)
def test_native_preview(monkeypatch, prompt, argv):
    monkeypatch.setattr(ask, "_apifit", lambda: (None, None))
    result = ask.preview(prompt, min_lines=5)
    assert result["argv"] == argv + ["--min-lines", "5"] == shlex.split(result["shell"])
    assert result["source"] == "native" and result["executed"] is False


@pytest.mark.parametrize("prompt, argv", CASES)
def test_real_optional_apifit(monkeypatch, prompt, argv):
    api = pytest.importorskip("apifit.ask")
    monkeypatch.setattr(ask, "_apifit", lambda: (api.ask, None))
    result = ask.preview(prompt, min_lines=5)
    assert result["argv"] == argv + ["--min-lines", "5"] and result["source"] == "apifit"


def test_real_optional_context():
    pytest.importorskip("apifit.context")
    result = ask.preview("find duplicates in path", min_lines=7)
    assert result["source"] == "apifit-context" and result["argv"][-2:] == ["--min-lines", "7"]


@pytest.mark.parametrize("prompt", ["find duplicates in --help", "plan refactoring in x --execute",
                                   "find duplicates in @file", "find duplicates in x; pwd", "execute refactoring"])
def test_invalid_prompt_does_not_call_apifit(monkeypatch, prompt):
    monkeypatch.setattr(ask, "_apifit", lambda: pytest.fail("invalid prompt reached ApiFit"))
    with pytest.raises(ValueError):
        ask.preview(prompt)


def test_conflicting_apifit_response_is_refused(monkeypatch):
    monkeypatch.setattr(ask, "_apifit", lambda: (lambda *_: {"schema": "apifit/ask/v1", "executed": False,
                        "operation": "redup.tasks", "argv": ["redup", "tasks", "x"]}, None))
    with pytest.raises(ValueError, match="conflicting ApiFit"):
        ask.preview("plan refactoring in x")


def test_cli_preview_has_no_scan_or_auto_update(monkeypatch):
    monkeypatch.setattr("redup.autoupdate.check_for_updates", lambda *_: pytest.fail("preview contacted update service"))
    monkeypatch.setattr("redup.cli_app.main.scan_command", lambda *_a, **_kw: pytest.fail("preview ran a scan"))
    runner = CliRunner()
    result = runner.invoke(app, ["ask", "find duplicates in src", "--min-lines", "3"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["argv"][-2:] == ["--min-lines", "3"]
    result = runner.invoke(app, ["api-registry"])
    assert result.exit_code == 0, result.output
    assert len(json.loads(result.output)["endpoints"]) == 2
    result = runner.invoke(app, ["ask", "find duplicates in src", "--min-lines", "0"])
    assert result.exit_code != 0
