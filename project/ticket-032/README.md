# Ticket 032: Expose --version flag in redup CLI entry points

- **ID**: ticket-032
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-08

## Goal and scope

Expose `--version` / `-V` on `redup` (`src/redup/cli_app/main.py`) and `redup-mcp` (`src/redup/mcp_server.py`) CLI entry points, with regression coverage in `tests/test_cli_version.py` (`PYTHON-DIST-002`). Linked GitHub issue: `semcod/redup#47`.

## Acceptance criteria

- [x] AC-01: `redup --version` and `redup-mcp --version` exit cleanly and print package version.
- [x] AC-02: `tests/test_cli_version.py`, existing MCP/CLI tests, `check_python_pack == []`, and `./project/governance-check.sh` pass cleanly (`GOV-PASS`).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
