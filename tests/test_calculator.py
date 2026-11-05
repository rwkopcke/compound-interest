"""Tests for the :func:`compound_interest.compound_interest` function."""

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
