"""Tests for the ``main`` command-line entry point."""

import pytest

from compound_interest import main


def _run_main(monkeypatch: pytest.MonkeyPatch, values: list[str]) -> int:
    """Run ``main`` with scripted answers; return its exit code."""
    answers = iter(values)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers, ""))
    try:
        main()
    except SystemExit as error:
        code = error.code
        return code if isinstance(code, int) else 1
    return 0


def test_main_normal_operation(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Main explains the function, prompts for inputs, and prints the result."""
    exit_code = _run_main(monkeypatch, ["1000", "5", "10", ""])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "compound_interest" in out
    assert "Principal" in out
    assert "Final amount" in out
    assert "Interest earned" in out
    assert "1,647.01" in out
    assert "647.01" in out


def test_main_negative_principal_exits_with_error(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A negative principal produces an error message and exit code 1."""
    exit_code = _run_main(monkeypatch, ["-100", "5", "10", "12"])
    out = capsys.readouterr().out
    assert exit_code == 1
    assert "Invalid input" in out
    assert "Final amount" not in out
