# Development Workflow

This project uses uv for Python environment and dependency management.

Development tools:
- pytest for automated testing.
- ruff for linting and formatting.
- mypy for type checking.
- uv run for project commands.

Type-check with `uv run mypy` (configured to check src and tests).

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
