# Development Workflow

This project uses uv for Python environment and dependency management.

Development tools:
- pytest for automated testing.
- ruff for linting and formatting.
- mypy for static type checking.
- uv check (Astral's ty checker) for a second, independent type check.
- uv run for project commands.

Required checks before reporting work complete:
- `uv run ruff format --check .`
- `uv run ruff check .`
- `uv run mypy`
- `uv check`
- `uv run pytest -q`

During implementation, run focused checks relevant to the current
change. Run the full gate before completion and after any correction
that could invalidate earlier results. Documentation-only changes do
not require rerunning numerical or functional tests unless they alter
commands, configuration, or documented behavior that must be verified.

All checks must pass. `uv run mypy` and `uv check` are separate
requirements; one does not replace the other. Report each result
explicitly and never mark work complete with a failed or unrun check.

## Multi-Agent Workflow

The primary orchestrator is cloud-orchestrator.

Development follows approved milestones and small,
independently verifiable coding assignments.

Project progress is recorded in:

docs/development-progress.md

Agents should consult this file when current task status
or previous development decisions are relevant.

Only authorized coding agents may modify the ledger.

Test results must reflect actual executions.

Do not install dependencies or modify project configuration
without the required authorization.
