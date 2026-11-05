"""Compound interest calculator.

Public API:

- :func:`compound_interest` — calculate the future value of an investment.
- :func:`main` — interactive command-line entry point.
"""

from .calculator import compound_interest
from .cli import main

__all__ = ["compound_interest", "main"]
