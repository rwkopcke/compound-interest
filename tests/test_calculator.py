"""Tests for the :func:`compound_interest.compound_interest` function."""

import math
from decimal import Decimal, Inexact, Rounded, Subnormal, Underflow, localcontext
from typing import cast

import pytest

from compound_interest import compound_interest


def test_normal_operation() -> None:
    """A standard investment grows by exactly the compound amount."""
    # 1000 at 5% for 10 years, compounded annually (1 period per year).
    annual = compound_interest(1000, 0.05, 10, 1)
    assert annual == pytest.approx(1000 * 1.05**10, rel=1e-12)
    assert annual == pytest.approx(1628.894626777442)

    # 1000 at 5% for 10 years, compounded monthly (the default).
    monthly = compound_interest(1000, 0.05, 10, 12)
    assert monthly == pytest.approx(1000 * (1 + 0.05 / 12) ** 120, rel=1e-12)
    assert monthly == pytest.approx(1647.00949769028)


def test_zero_interest() -> None:
    """With a zero rate, the principal comes back unchanged."""
    assert compound_interest(1000, 0.0, 10, 12) == 1000.0
    assert compound_interest(250.5, 0.0, 25, 4) == 250.5


def test_large_balance_currency_accuracy() -> None:
    """An ordinary large balance retains exact cents."""
    assert compound_interest(1e13, 0.075, 1, 1) == 10750000000000.0


def test_daily_compounding_currency_accuracy() -> None:
    """Daily compounding retains cents instead of amplifying float base error."""
    # Independently established high-precision value, rounded to a float.
    expected = 34900441668065.668
    assert compound_interest(1e13, 0.05, 25, 365) == pytest.approx(expected, rel=0, abs=0.01)


def test_subnormal_intermediate_power() -> None:
    """Subnormal float powers must not destroy a representable final balance."""
    # Independent reference via Decimal ln/exp rather than the production power.
    with localcontext() as context:
        context.prec = 100
        expected = float(Decimal("1e308") * (Decimal("0.5").ln() * Decimal("1074.5")).exp())
    assert compound_interest(1e308, -0.5, 1074.5, 1) == pytest.approx(expected, rel=1e-12)


def test_subnormal_rate_per_period() -> None:
    """A subnormal per-period float rate must not lose accumulated growth."""
    assert compound_interest(1, 1e-15, 1e15, 10**308) == pytest.approx(math.e, rel=1e-12)


def test_decimal_overflow_raises_public_overflow_error() -> None:
    """Overflow beyond even Decimal's exponent range uses the public exception."""
    with pytest.raises(OverflowError, match="result is too large to represent as a float"):
        compound_interest(1, 1e308, 1e308, 1)


def test_final_subnormal_result() -> None:
    """The final float may be subnormal without losing intermediate accuracy."""
    assert compound_interest(1, -0.5, 1074, 1) == float.fromhex("0x0.0000000000001p-1022")


def test_caller_inexact_and_rounded_traps_do_not_leak() -> None:
    """Traps enabled on the caller's context must not affect the calculation.

    The calculation runs in a fresh Decimal context with the standard
    traps, so a caller that has trapped Inexact and Rounded gets the
    normal result instead of a Decimal exception.
    """
    with localcontext() as caller:
        caller.traps[Inexact] = True
        caller.traps[Rounded] = True
        result = compound_interest(1000, 0.05, 10, 12)
    assert result == pytest.approx(1647.00949769028)


def test_caller_underflow_traps_do_not_break_normal_calculation() -> None:
    """Caller Underflow/Subnormal traps must not affect an ordinary result."""
    with localcontext() as caller:
        caller.traps[Underflow] = True
        caller.traps[Subnormal] = True
        result = compound_interest(1000, 0.05, 10, 12)
    assert result == pytest.approx(1647.00949769028)


def test_tiny_rate_huge_years() -> None:
    """Tiny per-period growth accumulates even when n * years overflows."""
    assert compound_interest(1, 1e-308, 1e308, 12) == pytest.approx(math.e, rel=1e-12)


@pytest.mark.parametrize("periods", [10**300, 10**400])
def test_unrepresentable_rate_per_period(periods: int) -> None:
    """A vanishing per-period rate must not erase representable total growth."""
    assert compound_interest(1, 1e-100, 1e100, periods) == pytest.approx(math.e, rel=1e-12)


def test_zero_years_preserves_principal() -> None:
    """Zero time returns the balance exactly before any numerical calculation."""
    assert compound_interest(1e13, 0.075, 0, 10**400) == 1e13


def test_true_result_underflow() -> None:
    """A genuinely unrepresentable tiny balance may underflow to zero."""
    assert compound_interest(1, -0.5, 1e308, 12) == 0.0


def test_negative_principal() -> None:
    """A negative principal is invalid and raises ValueError."""
    with pytest.raises(ValueError, match="principal"):
        compound_interest(-100, 0.05, 10)


def test_rate_beyond_minus_100_percent() -> None:
    """A rate of -100% or lower would erase or invert the balance."""
    with pytest.raises(ValueError, match="annual_rate"):
        compound_interest(1000, -1.0, 10)
    with pytest.raises(ValueError, match="annual_rate"):
        compound_interest(1000, -1.5, 10)


def test_negative_years() -> None:
    """Time cannot run backwards."""
    with pytest.raises(ValueError, match="years"):
        compound_interest(1000, 0.05, -1)


def test_zero_compounding_periods() -> None:
    """At least one compounding period per year is required."""
    with pytest.raises(ValueError, match="periods_per_year"):
        compound_interest(1000, 0.05, 10, 0)


@pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
def test_non_finite_principal_rejected(bad_value: float) -> None:
    """NaN and infinities dodge the < 0 range check, so they are rejected explicitly."""
    with pytest.raises(ValueError, match="principal"):
        compound_interest(bad_value, 0.05, 10)


@pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
def test_non_finite_annual_rate_rejected(bad_value: float) -> None:
    """NaN and infinities are not valid interest rates."""
    with pytest.raises(ValueError, match="annual_rate"):
        compound_interest(1000, bad_value, 10)


@pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
def test_non_finite_years_rejected(bad_value: float) -> None:
    """NaN and infinities are not valid time periods."""
    with pytest.raises(ValueError, match="years"):
        compound_interest(1000, 0.05, bad_value)


def test_float_compounding_periods_rejected() -> None:
    """A non-integral float is not an integer number of periods."""
    with pytest.raises(ValueError, match="periods_per_year must be an integer"):
        compound_interest(1000, 0.05, 10, cast(int, 2.5))  # cast is a deliberate lie


def test_whole_float_compounding_periods_rejected() -> None:
    """Even a float holding a whole number (12.0) fails the integer requirement."""
    with pytest.raises(ValueError, match="periods_per_year must be an integer"):
        compound_interest(1000, 0.05, 10, cast(int, 12.0))  # cast is a deliberate lie


def test_string_compounding_periods_rejected() -> None:
    """Strings are not integers and must fail validation, not the calculation."""
    with pytest.raises(ValueError, match="periods_per_year must be an integer"):
        compound_interest(1000, 0.05, 10, cast(int, "12"))  # cast is a deliberate lie


def test_overflow_raises() -> None:
    """A result too large for a float raises OverflowError."""
    with pytest.raises(OverflowError):
        compound_interest(1000, 0.05, 1e7, 12)


def test_huge_principal_overflow_raises() -> None:
    """A near-max float principal can overflow in the final multiplication.

    (1 + 0.05 / 12) ** 144 * 1e308 ≈ 1.82e308 exceeds the largest float,
    so the result is not finite and must raise, not silently return inf.
    """
    with pytest.raises(OverflowError):
        compound_interest(1e308, 0.05, 12, 12)


def test_zero_principal_does_not_overflow() -> None:
    """Zero principal yields exactly zero even when the growth would overflow."""
    assert compound_interest(0, 0.05, 1e7, 12) == 0.0


def test_representable_result_despite_intermediate_overflow() -> None:
    """2 ** 1100 overflows a float, but the final value 1e-100 * 2 ** 1100 is representable.

    The reference uses exact integer arithmetic, not the implementation's formula.
    """
    expected = float(Decimal("1e-100") * (Decimal(2) ** 1100))
    assert compound_interest(1e-100, 1.0, 1100, 1) == pytest.approx(expected, rel=1e-12)


def test_representable_result_despite_intermediate_underflow() -> None:
    """0.5 ** 1100 underflows to 0.0, but 1e308 * 0.5 ** 1100 is representable.

    The reference uses Decimal, not the implementation's formula.
    """
    expected = float(Decimal("1e308") * (Decimal("0.5") ** 1100))
    assert compound_interest(1e308, -0.5, 1100, 1) == pytest.approx(expected, rel=1e-12)


def test_huge_period_count_keeps_precision() -> None:
    """With 10 ** 16 periods per year, the growth must not round away to 1.0.

    The reference uses high-precision Decimal ln/exp, not the implementation's
    log-domain formula.
    """
    with localcontext() as ctx:
        ctx.prec = 60
        periods = Decimal(10) ** 16
        base = Decimal(1) + Decimal("0.05") / periods
        expected = float(Decimal(1000) * (periods * base.ln()).exp())
    # Sanity anchor: the reference must be the textbook ~1051.2711, not 1000.0.
    assert expected == pytest.approx(1051.2711, rel=1e-6)
    assert compound_interest(1000, 0.05, 1, 10**16) == pytest.approx(expected, rel=1e-12)
