"""Core compound interest calculations."""

import math
from decimal import (
    MAX_EMAX,
    MIN_EMIN,
    Clamped,
    Context,
    Decimal,
    DivisionByZero,
    FloatOperation,
    Inexact,
    InvalidOperation,
    Rounded,
    Subnormal,
    Underflow,
    localcontext,
)
from decimal import (
    Overflow as DecimalOverflow,
)

__all__ = ["compound_interest"]


def compound_interest(
    principal: float,
    annual_rate: float,
    years: float,
    periods_per_year: int = 12,
) -> float:
    """Calculate the future value of an investment with compound interest.

    Applies the standard formula ``A = P * (1 + r / n) ** (n * t)`` where
    ``P`` is the principal, ``r`` the annual rate as a decimal (0.05 for
    5%), ``n`` the number of compounding periods per year, and ``t`` the
    time in years.

    Inputs are converted from their decimal string representations and
    calculated with Decimal at a minimum precision of 50 significant digits.
    Precision increases for tiny per-period rates so adding them to 1 does
    not erase growth. Only the final amount is converted back to a float.
    The calculation runs in a fresh, isolated Decimal context with the
    standard traps, so traps the caller has enabled on its own context
    (for example Inexact or Rounded) cannot alter the result or raise.

    Args:
        principal: Initial amount of money. Must be a finite,
            non-negative number.
        annual_rate: Annual interest rate as a decimal (0.05 == 5%).
            Must be finite and greater than -1 (i.e. better than -100%).
        years: Time the money is invested for, in years.
            Must be a finite, non-negative number.
        periods_per_year: Number of compounding periods per year
            (1 = annual, 12 = monthly, 365 = daily). Must be an integer
            of at least 1; a float such as ``12.0`` is not accepted.

    Returns:
        The accumulated amount after ``years``, including all interest.
        A true result below the smallest positive float underflows to
        ``0.0``.

    Raises:
        ValueError: If ``principal``, ``annual_rate``, or ``years`` is
            non-finite or outside its valid range, or if
            ``periods_per_year`` is not an integer of at least 1.
        OverflowError: If the result is too large to represent as a float.
        TypeError: If a numeric input is of an unsupported type (for
            example a string principal).
    """
    if not math.isfinite(principal):
        raise ValueError(f"principal must be a finite number, got {principal}")
    if principal < 0:
        raise ValueError(f"principal must be non-negative, got {principal}")
    if not math.isfinite(annual_rate):
        raise ValueError(f"annual_rate must be a finite number, got {annual_rate}")
    if annual_rate <= -1:
        raise ValueError(f"annual_rate must be greater than -1, got {annual_rate}")
    if not math.isfinite(years):
        raise ValueError(f"years must be a finite number, got {years}")
    if years < 0:
        raise ValueError(f"years must be non-negative, got {years}")
    if isinstance(periods_per_year, bool) or not isinstance(periods_per_year, int):
        raise ValueError(
            f"periods_per_year must be an integer, "
            f"got {periods_per_year!r} ({type(periods_per_year).__name__})"
        )
    if periods_per_year < 1:
        raise ValueError(f"periods_per_year must be at least 1, got {periods_per_year}")
    if principal == 0 or years == 0 or annual_rate == 0:
        return principal

    # A fresh Context does not copy the caller's traps, but its defaults come
    # from the mutable DefaultContext; state the standard traps explicitly so
    # neither the caller's nor a modified DefaultContext can change behavior.
    isolated = Context(prec=50, Emax=MAX_EMAX, Emin=MIN_EMIN)
    isolated.traps = {
        InvalidOperation: True,
        DivisionByZero: True,
        DecimalOverflow: True,
        Inexact: False,
        Underflow: False,
        Subnormal: False,
        Rounded: False,
        Clamped: False,
        FloatOperation: False,
    }
    try:
        with localcontext(isolated) as context:
            rate = Decimal(str(annual_rate))
            periods = Decimal(periods_per_year)
            rate_per_period = rate / periods
            if rate_per_period != 0:
                context.prec = max(50, -rate_per_period.adjusted() + 50)
                rate_per_period = rate / periods
            base = Decimal(1) + rate_per_period
            exponent = periods * Decimal(str(years))
            result_decimal = Decimal(str(principal)) * (base**exponent)
            result = float(result_decimal)
    except DecimalOverflow, OverflowError:
        raise OverflowError("result is too large to represent as a float") from None
    if not math.isfinite(result):
        raise OverflowError(f"result is too large to represent as a float (got {result})")
    return result
