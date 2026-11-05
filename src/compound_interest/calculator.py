"""Core compound interest calculations."""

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

    Args:
        principal: Initial amount of money. Must be non-negative.
        annual_rate: Annual interest rate as a decimal (0.05 == 5%).
            Must be greater than -1 (i.e. better than -100%).
        years: Time the money is invested for, in years.
            Must be non-negative.
        periods_per_year: Number of compounding periods per year
            (1 = annual, 12 = monthly, 365 = daily). Must be at least 1.

    Returns:
        The accumulated amount after ``years``, including all interest.

    Raises:
        ValueError: If any input is outside its valid range.
    """
    if principal < 0:
        raise ValueError(f"principal must be non-negative, got {principal}")
    if annual_rate <= -1:
        raise ValueError(f"annual_rate must be greater than -1, got {annual_rate}")
    if years < 0:
        raise ValueError(f"years must be non-negative, got {years}")
    if periods_per_year < 1:
        raise ValueError(f"periods_per_year must be at least 1, got {periods_per_year}")
    return principal * (1 + annual_rate / periods_per_year) ** (periods_per_year * years)
