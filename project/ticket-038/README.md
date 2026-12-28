# Ticket 038: Atlas r6.35 K01 document push CI root cause and close merged ticket-008 projection

- **ID**: ticket-038
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-28

## Goal and scope

Resolve Atlas r6.35 `K01` (`semcod/redup` push `Locked tests` `GOV-SYNC-001` failure on Python 3.10 and 3.13) by documenting the exact root cause under `docs/analysis/` and closing the stale `project/ticket-008/README.md` projection for already-merged PR `#13` (`1f81dee2b4600c36452555ad37ad11aa6327b07f`). Zero governance gates weakened, zero managed hashes edited, zero PR `#54` reporter code modified.

## Acceptance criteria

- [x] AC-01: Root cause analysis (`GOV-SYNC-001` from stale `ticket-008` `standardAdoption` projection across 6 PR/main pairs) is recorded in `docs/analysis/atlas-r635-k01-redup-push-ci-root-cause.md` and `.report.json`, indexed in `docs/README.md`.
- [x] AC-02: `project/ticket-008/README.md` projection is updated to `DONE` / `VERIFIED` referencing PR `#13` (`receipt:github-pr:semcod/redup:13`) with zero governance weakening.
- [x] AC-03: `project/governance-check.sh` and full `pytest` (including `wellmanifest_governance`) pass locally, followed by PR and post-merge `push` `Locked tests` (`test (3.10)` and `test (3.13)`).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
