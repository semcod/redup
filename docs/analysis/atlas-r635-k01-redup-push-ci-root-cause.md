---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r635-k01-redup-push-ci-root-cause",
  "kind": "analysis",
  "scope": "repository",
  "version": 1,
  "title": "Atlas r6.35 K01: przyczyna GOV-SYNC-001 na push CI i zamknięcie projekcji ticket-008",
  "status": "proposed",
  "owner": "semcod/redup",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "de17cb5a09035babb246a2bcf8836427ebe1d6f0",
  "affected_repositories": [
    "semcod/redup"
  ],
  "evidence": [
    "https://github.com/semcod/redup/actions/runs/52319584889",
    "https://github.com/semcod/redup/pull/13",
    "https://github.com/semcod/redup/blob/de17cb5a09035babb246a2bcf8836427ebe1d6f0/.github/workflows/test-locked.yml"
  ]
}
---

# Atlas r6.35 K01: przyczyna GOV-SYNC-001 na push CI i zamknięcie projekcji ticket-008

<!-- docs:section question -->
## Question
Why did six consecutive `semcod/redup` PRs (`#48`, `#49`, `#50`, `#52`, `#53`, `#54`) pass `Locked tests` on `pull_request` yet fail on `push` to `main` with `GOV-SYNC-001` before pytest collected any tests, and how is it fixed without weakening any governance check?

<!-- docs:section scope -->
## Scope
Anchored to `semcod/redup @ de17cb5a09035babb246a2bcf8836427ebe1d6f0`. Strictly closes the stale `project/ticket-008/README.md` projection for already-merged PR `#13` and documents the root cause. Zero governance checks weakened, zero managed hashes changed, zero PR `#54` reporter code edited.

<!-- docs:section method -->
## Method
1. Compared `test-locked.yml` `pull_request` vs `push` runs for `#48`–`#54` and inspected failed logs of run `52319584889`.
2. Audited `wellmanifest_governance.py` (`_resolve_base`, `pytest_sessionstart`) and `.governance/governance_check.py` (`atomic_standard_adoption_paths`, line `4640`).
3. Checked `delivery.standardAdoption` declarations across `project/` and verified PR `#13` merge evidence in `.git/new-project/terminal-receipts.json`.

<!-- docs:section evidence -->
## Evidence
All six run pairs, exact SHAs, receipt references, and error codes are recorded in [atlas-r635-k01-redup-push-ci-root-cause.report.json](atlas-r635-k01-redup-push-ci-root-cause.report.json).

<!-- docs:section facts -->
## Facts
- **Six green-PR / red-main pairs**: `#48` (`48017743957` / `48018832701`), `#49` (`49800843892` / `49801811674`), `#50` (`49811561580` / `49811701688`), `#52` (`50614671032` / `50615813330`), `#53` (`51132033091` / `51132737797`), `#54` (`52319133738` / `52319584889`). PR `#54` did not introduce the regression.
- **Exact failure**: run `52319584889` failed in both Python `3.10` and `3.13` inside `wellmanifest_governance.py:173` (`GOV-SYNC-001` -> `GOV-PACKAGING-003`, exit `3`) before test collection.
- **Exact root cause**: `project/ticket-008/intent.json` is the **only** ticket on `main` declaring `delivery.standardAdoption`. PR `#13` merged on `2026-09-28T16:39:34Z` (`1f81dee2b4600c36452555ad37ad11aa6327b07f`, `receipt:github-pr:semcod/redup:13`), yet `project/ticket-008/README.md` still declared `Status: IN_PROGRESS` / `Workflow state: PUBLICATION`. Locally `.git/new-project/terminal-receipts.json` masks it; on fresh GitHub Actions `push` runners (`base == HEAD`, `changed == []`, no local receipts), `governance_check.py:4640` falls back to `active` tickets including `ticket-008`, firing `GOV-SYNC-001`.

<!-- docs:section hypotheses -->
## Hypotheses
Closing `project/ticket-008/README.md` to `DONE` / `VERIFIED` (matching the existing `ticket-007` precedent) removes `ticket-008` from `active` on fresh CI runners so `Locked tests` executes both Python `3.10` and `3.13` on `push` to `main` with unmodified governance.

<!-- docs:section limitations -->
## Limitations
- Closing the projection grants no new review or approval authority; it records the already-merged PR `#13` integration.
- Other historical `IN_PROGRESS` tickets without `standardAdoption` remain untouched outside this minimal fix scope.

<!-- docs:section recommendations -->
## Recommendations
1. Keep all governance gates, managed hashes, and PR `#54` reporter fixes intact.
2. Verify post-merge `push` `Locked tests` (`test (3.10)` and `test (3.13)`) on `main` immediately after merging `ticket-038`.
