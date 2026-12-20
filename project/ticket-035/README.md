# Ticket 035: Expose bounded NL duplicate scan and refactoring preview

- **ID**: ticket-035
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-20

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION under semcod/gitev PLF-018 and the request to implement sequential ApiFit and WellManifest NL adoption. Add deterministic PL/EN preview commands for duplicate scanning and dry-run refactoring tasks. Use optional ApiFit with context binding when available; preserve the native path and existing CLI behavior.

## Acceptance criteria

- [x] AC-01: Match the same bounded scan and dry-run task operations in native and optional ApiFit modes.
- [x] AC-02: Validate path and minimum lines; reject unknown or conflicting operations and never start a scan or update in the preview.
- [x] AC-03: Verify CLI registry, direct argv parity and regression tests.

## Verification and usage

18 focused tests passed with the real ApiFit context adapter from merged PR semcod/apifit#20. The complete suite passed 321 tests, 6 skipped, using the locked dependency environment. The first run exposed fixture Git ancestry when temporary directories were placed in repository recovery; the corrected run uses GIT_CEILING_DIRECTORIES for the recovery parent and preserves the same product code.

```sh
redup ask "znajdź duplikaty w src" --min-lines 5
redup ask "zaplanuj refaktoryzację w src"
redup api-registry
```

The commands return inert argv previews. The actual scan and dry-run task commands retain their existing behavior.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
