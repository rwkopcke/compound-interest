"""Command-line interface for the compound interest calculator."""

import math

from .calculator import compound_interest

__all__ = ["main"]


def _prompt_float(label: str, *, default: float | None = None) -> float:
    """Read a float from the user, re-asking until the input parses."""
    hint = f" [default: {default}]" if default is not None else ""
    while True:
        print(f"{label}{hint}: ", end="", flush=True)
        raw = input().strip()
        if not raw:
            if default is None:
                print("  A value is required. Please try again.")
                continue
            return default
        try:
            return float(raw)
        except ValueError:
            print(f"  '{raw}' is not a valid number. Please try again.")


def _prompt_int(label: str, *, default: int | None = None) -> int:
    """Read a whole number from the user, re-asking until the input parses."""
    hint = f" [default: {default}]" if default is not None else ""
    while True:
        print(f"{label}{hint}: ", end="", flush=True)
        raw = input().strip()
        if not raw:
            if default is None:
                print("  A value is required. Please try again.")
                continue
            return default
        try:
            return int(raw)
        except ValueError:
            print(f"  '{raw}' is not a valid whole number. Please try again.")


def main() -> None:
    """Run the interactive compound interest calculator.

    Explains what the ``compound_interest`` function does, prompts for its
    named inputs (principal, annual rate, years, compounding periods per
    year), calls ``compound_interest`` with those inputs, and prints the
    named results (final amount, interest earned, growth factor).

    If the inputs describe an invalid calculation (for example a negative
    principal, a non-finite value, or a result that overflows), a friendly
    error is printed and the program exits with status 1.  End-of-file while
    reading (for example from a closed pipe) exits with status 1; a keyboard
    interrupt (Ctrl-C) exits with status 130.  Neither prints a traceback.

    Raises:
        SystemExit: With status 1 or 130 in the cases described above.
    """
    print("=" * 60)
    print("Compound Interest Calculator")
    print("=" * 60)
    print("The compound_interest function projects the growth of an investment")
    print("when the investment's interest is added to the principal and earns")
    print("interest of its own in later periods.")
    print("    A = P * (1 + r / n) ** (n * t)")
    print("with P the principal, r the annual rate, n the compounding")
    print("periods per year, and t the time in years.")
    print()

    try:
        principal = _prompt_float("Principal (initial investment, e.g. 1000)")
        rate_percent = _prompt_float("Annual interest rate, in percent (e.g. 5 for 5%)")
        years = _prompt_float("Investment period, in years")
        periods = _prompt_int("Compounding periods per year", default=12)
    except EOFError:
        print("\nNo more input available; exiting.")
        raise SystemExit(1) from None
    except KeyboardInterrupt:
        print("\nInterrupted; exiting.")
        raise SystemExit(130) from None

    print()

    try:
        final_amount = compound_interest(principal, rate_percent / 100, years, periods)
    except OverflowError:
        print("Invalid input: the result is too large to calculate (numeric overflow).")
        raise SystemExit(1) from None
    except ValueError as error:
        print(f"Invalid input: {error}")
        raise SystemExit(1) from None

    interest_earned = final_amount - principal
    print("Results")
    print("-" * 60)
    print(f"Final amount:    {final_amount:,.2f}")
    print(f"Interest earned: {interest_earned:,.2f}")
    if principal:
        growth = final_amount / principal
        if math.isfinite(growth):
            print(f"Growth factor:   {growth:,.4f}x")
        else:
            print("Growth factor:   too large to display")
    else:
        print("Growth factor:   N/A (principal is zero)")
