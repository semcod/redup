# Ticket 033: Unify SimHash line comment scanning

- **ID**: ticket-033
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-16

## Goal and scope

Use one scanning loop for hash and double-slash comments in SimHash.

SESSION_EXECUTION_AUTHORIZATION covers this pilot, tests, commit, push and pull request. Independent review is required for merge.

## Acceptance criteria

- [x] AC-01: Preserve newline, UTF-8, division, quotes and block comment boundaries.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
