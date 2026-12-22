# Ticket 036: Refresh compatible minor/patch uv.lock dependencies (PLF-20329)

- **ID**: ticket-036
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-22
- **Planfile**: PLF-20329

## Goal and scope

Refresh `goal` (`2.2.1 -> 2.2.14`) and compatible minor/patch locked dependencies in `uv.lock` without major bumps:
`aiohttp` (`3.14.3 -> 3.14.5`), `anyio` (`4.14.2 -> 4.16.0`), `ast-serialize` (`0.6.0 -> 0.13.1`), `certifi` (`2026.7.22 -> 2026.11.20`), `cffi` (`2.1.0 -> 2.1.1`), `charset-normalizer` (`3.4.9 -> 3.5.3`), `click` (`8.4.2 -> 8.5.1`), `coverage` (`7.15.2 -> 7.16.2, 7.18.0`), `gitpython` (`3.1.57 -> 3.2.1`), `httpx` (`0.28.1 -> 0.29.0`), `idna` (`3.18 -> 3.22`), `iniconfig` (`2.3.0 -> 2.3.1`), `librt` (`0.13.0 -> 0.17.0`), `markupsafe` (`3.0.3 -> 3.0.4`), `mypy` (`2.3.0 -> 2.5.0`), `mypy-extensions` (`1.1.0 -> 1.2.0`), `pytest` (`9.1.1 -> 9.2.0`), `ruff` (`0.16.0 -> 0.17.8`), `yarl` (`1.24.5 -> 1.25.1`).

## Acceptance criteria

- [x] AC-01: `goal dependencies --catalog .github/internal-dependencies.json --check` reports `"fresh": true`.
- [x] AC-02: Locked `pytest` suite passes without failures.
- [x] AC-03: `./project/governance-check.sh` and `wellman check` pass with 0 errors.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
