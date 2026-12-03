# compound-interest

A small command-line tool that calculates the future value of an investment
with compound interest:

```
A = P * (1 + r / n) ** (n * t)
```

where `P` is the principal, `r` the annual interest rate (decimal), `n` the
number of compounding periods per year, and `t` the number of years.

## Run

```bash
uv sync
uv run compound-interest
```

(`uv run python -m compound_interest` works too.)

You will be prompted for the principal, annual rate (percent), investment
period (years), and compounding periods per year (default 12). The tool then
prints the final amount, total interest earned, and growth factor (shown as
N/A when the principal is zero, since the factor would be undefined).

## Development

```bash
uv add --dev <package>    # add a dev dependency
uv run ruff format .      # format
uv run ruff check .       # lint
uv run mypy               # type-check with mypy
uv check                  # type-check with Astral ty via uv
uv run pytest             # run the tests
```

All checks are required and must pass before development work is
considered complete. mypy and `uv check` are independent type checks;
one does not replace the other.

## Structure

compound-interest/
├── pyproject.toml             # metadata, console script, ruff + mypy + pytest config
├── README.md
├── src/compound_interest/
│   ├── __init__.py            # public API: re-exports compound_interest, main
│   ├── calculator.py          # compound_interest() — pure math + validation
│   ├── cli.py                 # main() — explain, prompt, call, print
│   └── __main__.py            # enables `uv run python -m compound_interest`
└── tests/
    ├── test_calculator.py     # the 3 required cases + edge cases
    └── test_cli.py            # main() with scripted stdin
