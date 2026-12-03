"""Tests for the ``main`` command-line entry point."""

import pytest

from compound_interest import main


def _run_main(monkeypatch: pytest.MonkeyPatch, values: list[str]) -> int:
    """Run ``main`` with scripted answers; return its exit code.

    Raises:
        AssertionError: If ``main`` asks for more input than ``values``
            provides, so a prompt-ordering bug fails loudly instead of
            looping on empty answers forever.
    """
    answers = iter(values)

    def fake_input(prompt: str = "") -> str:
        try:
            return next(answers)
        except StopIteration:
            msg = "main requested more input than expected"
            raise AssertionError(msg) from None

    monkeypatch.setattr("builtins.input", fake_input)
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
    assert "Principal (initial investment, e.g. 1000)" in out
    assert "Final amount:    1,647.01" in out
    assert "Interest earned: 647.01" in out
    assert "Growth factor:   1.6470x" in out


def test_main_large_balance_currency_accuracy(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An ordinary large balance retains cents in both displayed amounts."""
    exit_code = _run_main(monkeypatch, ["10000000000000", "7.5", "1", "1"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Final amount:    10,750,000,000,000.00" in out
    assert "Interest earned: 750,000,000,000.00" in out


def test_main_daily_compounding_currency_accuracy(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Daily compounding on a large balance displays independently verified cents."""
    exit_code = _run_main(monkeypatch, ["10000000000000", "5", "25", "365"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Final amount:    34,900,441,668,065.67" in captured.out
    assert "34,900,441,668,053.11" not in captured.out
    assert "Traceback" not in captured.out + captured.err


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
    assert "Traceback" not in out


def test_main_nan_principal_exits_with_error(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """'nan' parses as a float but is non-finite, so it is rejected with exit 1."""
    exit_code = _run_main(monkeypatch, ["nan", "5", "10", "12"])
    out = capsys.readouterr().out
    assert exit_code == 1
    assert "Invalid input" in out
    assert "Final amount" not in out
    assert "Traceback" not in out


def test_main_overflowing_calculation_exits_with_error(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Valid inputs whose result overflows exit 1 with a friendly message, no traceback."""
    exit_code = _run_main(monkeypatch, ["1000", "5", "10000000", "12"])
    out = capsys.readouterr().out
    assert exit_code == 1
    assert "Invalid input" in out
    assert "Final amount" not in out
    assert "Traceback" not in out


def test_main_eof_exits_1_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """EOF while prompting (as from a short pipe) exits 1 without a traceback."""
    answers = iter(["1000"])

    def fake_input(prompt: str = "") -> str:
        try:
            return next(answers)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", fake_input)
    with pytest.raises(SystemExit) as excinfo:
        main()
    out = capsys.readouterr().out
    assert excinfo.value.code == 1
    assert "Traceback" not in out


def test_main_keyboard_interrupt_exits_130_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Ctrl-C while prompting exits 130 without a traceback."""

    def fake_input(prompt: str = "") -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", fake_input)
    with pytest.raises(SystemExit) as excinfo:
        main()
    out = capsys.readouterr().out
    assert excinfo.value.code == 130
    assert "Traceback" not in out


def test_main_zero_principal_shows_na_growth_factor(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """With a zero principal the growth factor is undefined and shown as N/A."""
    exit_code = _run_main(monkeypatch, ["0", "5", "10", "12"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Final amount:    0.00" in out
    assert "Growth factor:   N/A (principal is zero)" in out


def test_main_too_large_growth_factor(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A growth factor too large for a float gets a friendly display line.

    1e-100 at 100% for 1100 years grows to about 1.36e231; dividing by the
    principal overflows a float, so the CLI must not print inf.
    """
    exit_code = _run_main(monkeypatch, ["1e-100", "100", "1100", "1"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Final amount:" in out
    assert "Growth factor:   too large to display" in out
    assert "infx" not in out
    assert "Traceback" not in out
