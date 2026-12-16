# Ticket 034: Reuse SimHash buckets during candidate lookup

- **ID**: ticket-034
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-16

## Goal and scope

Use one bucket lookup and absolute line distance per comparison. Preserve pair order, matching thresholds and group isolation.

SESSION_EXECUTION_AUTHORIZATION covers the second refactoring pilot, local testing, commit, push and PR. Independent review owns integration.

## Acceptance criteria

- [x] AC-01: Use one bucket lookup and absolute line distance per comparison. Preserve pair order, matching thresholds and group isolation.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
