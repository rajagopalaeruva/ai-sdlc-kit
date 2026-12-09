# S2 dry run (2026-12-09)

Moves use `git mv`; edits are exact-text replacements; new files are added. Nothing is deleted. Layout flips to `v2`.

## Moves (23)

* `pipeline/features/feature-1-technician-availability.md` -> `sdlc-docs/state/workflows/feature-001/spec.md`
* `pipeline/features/feature-2-parts-reservation.md` -> `sdlc-docs/state/workflows/feature-002/spec.md`
* `pipeline/plans/feature-2-plan.md` -> `sdlc-docs/state/workflows/feature-002/plan.md`
* `pipeline/decisions/feature-1-decisions.md` -> `sdlc-docs/state/workflows/feature-001/decisions.md`
* `pipeline/decisions/feature-2-decisions.md` -> `sdlc-docs/state/workflows/feature-002/decisions.md`
* `pipeline/bugs/bug-001-booking-overlap.md` -> `sdlc-docs/state/workflows/bug-001/bug.md`
* `pipeline/bugs/bug-002-job-time-range-validation.md` -> `sdlc-docs/state/workflows/bug-002/bug.md`
* `pipeline/bugs/bug-003-validation-error-contract.md` -> `sdlc-docs/state/workflows/bug-003/bug.md`
* `pipeline/bugs/bug-004-non-scheduled-jobs-block-calendar.md` -> `sdlc-docs/state/workflows/bug-004/bug.md`
* `pipeline/decisions/adr/ADR-001-serialise-stock-changes-with-one-lock.md` -> `sdlc-docs/knowledge/architecture/decisions/ADR-001-serialise-stock-changes-with-one-lock.md`
* `pipeline/decisions/adr/ADR-002-validate-everything-then-apply.md` -> `sdlc-docs/knowledge/architecture/decisions/ADR-002-validate-everything-then-apply.md`
* `pipeline/decisions/adr/ADR-003-store-reservations-separately-from-jobs.md` -> `sdlc-docs/knowledge/architecture/decisions/ADR-003-store-reservations-separately-from-jobs.md`
* `pipeline/decisions/adr/ADR-004-map-errors-to-apierror-in-one-place.md` -> `sdlc-docs/knowledge/architecture/decisions/ADR-004-map-errors-to-apierror-in-one-place.md`
* `pipeline/decisions/adr/ADR-005-parse-quantity-strictly-on-the-reservation-request-only.md` -> `sdlc-docs/knowledge/architecture/decisions/ADR-005-parse-quantity-strictly-on-the-reservation-request-only.md`
* `pipeline/rules/booking-conflicts.md` -> `sdlc-docs/knowledge/development/booking-conflicts.md`
* `pipeline/rules/api-error-contract.md` -> `sdlc-docs/knowledge/development/api-error-contract.md`
* `pipeline/memory/memory_store.json` -> `sdlc-docs/memory/memory_store.json`
* `pipeline/runs/next-session-brief.md` -> `sdlc-docs/state/runs/next-session-brief.md`
* `pipeline/runs/s0-retirement-log.md` -> `sdlc-docs/state/runs/s0-retirement-log.md`
* `pipeline/runs/s1-resolver-log.md` -> `sdlc-docs/state/runs/s1-resolver-log.md`
* `tools/memory_pipeline/data/extract-sources.json` -> `sdlc-docs/memory/config/extract-sources.json`
* `tools/memory_pipeline/data/replay-seed.json` -> `sdlc-docs/memory/config/replay-seed.json`
* `pipeline/config/memory-project.json` -> `sdlc-docs/memory/config/memory-project.json`

## Edited in place (11)

* `pipeline/config/paths.json`: 1 replacement(s)
* `scripts/pipeline_tools/resolver.py`: 3 replacement(s)
* `scripts/pipeline_tools/status.py`: 3 replacement(s)
* `scripts/tests/test_resolver.py`: 2 replacement(s)
* `scripts/pipeline_tools/guard_selftest.py`: 1 replacement(s)
* `scripts/tests/test_guard_selftest.py`: 1 replacement(s)
* `.claude/skills/bug-analysis-skill/scripts/next_id.py`: 2 replacement(s)
* `tools/memory_pipeline/src/extract.mjs`: 2 replacement(s)
* `tools/memory_pipeline/test/bugs.test.mjs`: 6 replacement(s)
* `tools/memory_pipeline/test/extract.test.mjs`: 5 replacement(s)
* `pipeline/decisions/adr/_index.md`: 1 replacement(s)

## Moved files rewritten by code (4)

* `sdlc-docs/memory/config/extract-sources.json`: 6 replacement(s)
* `sdlc-docs/memory/config/memory-project.json`: 2 replacement(s)
* `sdlc-docs/memory/config/replay-seed.json`: 12 replacement(s)
* `sdlc-docs/memory/memory_store.json`: 12 replacement(s)

## New files (34)

* `ai-sdlc/docs/path-map.md` (69 lines)
* `scripts/tests/test_s2.py` (101 lines)
* `sdlc-docs/knowledge/architecture/decisions/_index.md` (48 lines)
* `sdlc-docs/knowledge/discovery/.gitkeep` (0 lines)
* `sdlc-docs/knowledge/migration/.gitkeep` (0 lines)
* `sdlc-docs/knowledge/operations/.gitkeep` (0 lines)
* `sdlc-docs/knowledge/security/.gitkeep` (0 lines)
* `sdlc-docs/knowledge/technical-debt/.gitkeep` (0 lines)
* `sdlc-docs/knowledge/testing/.gitkeep` (0 lines)
* `sdlc-docs/memory/.gitignore` (5 lines)
* `sdlc-docs/state/workflows/bug-001/audit.md` (10 lines)
* `sdlc-docs/state/workflows/bug-001/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/bug-001/state.json` (128 lines)
* `sdlc-docs/state/workflows/bug-001/state.md` (15 lines)
* `sdlc-docs/state/workflows/bug-002/audit.md` (10 lines)
* `sdlc-docs/state/workflows/bug-002/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/bug-002/state.json` (128 lines)
* `sdlc-docs/state/workflows/bug-002/state.md` (15 lines)
* `sdlc-docs/state/workflows/bug-003/audit.md` (10 lines)
* `sdlc-docs/state/workflows/bug-003/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/bug-003/state.json` (128 lines)
* `sdlc-docs/state/workflows/bug-003/state.md` (15 lines)
* `sdlc-docs/state/workflows/bug-004/audit.md` (10 lines)
* `sdlc-docs/state/workflows/bug-004/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/bug-004/state.json` (103 lines)
* `sdlc-docs/state/workflows/bug-004/state.md` (15 lines)
* `sdlc-docs/state/workflows/feature-001/audit.md` (10 lines)
* `sdlc-docs/state/workflows/feature-001/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/feature-001/state.json` (116 lines)
* `sdlc-docs/state/workflows/feature-001/state.md` (22 lines)
* `sdlc-docs/state/workflows/feature-002/audit.md` (10 lines)
* `sdlc-docs/state/workflows/feature-002/metrics.md` (3 lines)
* `sdlc-docs/state/workflows/feature-002/state.json` (159 lines)
* `sdlc-docs/state/workflows/feature-002/state.md` (17 lines)
* `sdlc-docs/state/runs/s2-generated-log.md` (written by --apply, the stage log)

## Migrated workflow state (owner reads this before --apply)

Evidence rule: the record wins. `migrated` = no human approval claimed (ADR-015 D-5, D-7).

### feature-001 (Feature 1 — Technician Availability Calendar), workflow status `done`, current stage `None`
Created 2026-11-10T14:51:40Z, updated 2026-12-08T14:05:05Z. Evidence: spec Status is 'Pre' (pre-baked reference); no plan file; index row 'Features without ADRs' for feature 1.

| Stage | Status | Approval | Note |
|---|---|---|---|
| requirements | done | migrated |  |
| adr | skipped | not_required | pre-baked reference; no pipeline records of this stage exist |
| design-review | skipped | migrated | pre-baked reference; no pipeline records of this stage exist |
| plan | skipped | migrated | pre-baked reference; no pipeline records of this stage exist |
| build | skipped | not_required | pre-baked reference; no pipeline records of this stage exist |
| test | skipped | migrated | pre-baked reference; no pipeline records of this stage exist |
| review | skipped | migrated | pre-baked reference; no pipeline records of this stage exist |

### feature-002 (Feature 2 — Parts Availability and Reservation), workflow status `done`, current stage `None`
Created 2026-11-11T14:16:14Z, updated 2026-11-17T14:52:18Z. Evidence: spec Status is 'Verified'; plan Status is 'Done' and all 13 tasks Built or Verified (4 Verified); 5 ADRs of feature 2, all accepted; ADR index: ADR-000 to ADR-005 have no Design review table (accepted before it existed); plan section 6.1 and a merge approval line.

| Stage | Status | Approval | Note |
|---|---|---|---|
| requirements | done | migrated |  |
| adr | done | not_required |  |
| design-review | skipped | migrated | ADR-001 to ADR-005 were accepted before design review existed (ADR index) |
| plan | done | migrated |  |
| build | done | not_required |  |
| test | done | migrated |  |
| review | done | migrated |  |

### bug-001 (BUG-001 - Booking overlap detection), workflow status `done`, current stage `None`
Created 2026-11-11T10:07:34Z, updated 2026-11-11T10:07:34Z. Evidence: bug Status word is 'Verified'; reproduce: section found; fix-proposal: section found; regression-test: section found; implement: section found; verify: section found.

| Stage | Status | Approval | Note |
|---|---|---|---|
| triage | done | migrated |  |
| reproduce | done | not_required |  |
| fix-proposal | done | migrated |  |
| regression-test | done | not_required |  |
| implement | done | not_required |  |
| verify | done | migrated |  |

### bug-002 (BUG-002 — Job accepted with end time at or before start time), workflow status `done`, current stage `None`
Created 2026-11-12T07:22:59Z, updated 2026-12-08T13:56:39Z. Evidence: bug Status word is 'Closed'; reproduce: section found; fix-proposal: section found; regression-test: section found; implement: section found; verify: section found.

| Stage | Status | Approval | Note |
|---|---|---|---|
| triage | done | migrated |  |
| reproduce | done | not_required |  |
| fix-proposal | done | migrated |  |
| regression-test | done | not_required |  |
| implement | done | not_required |  |
| verify | done | migrated |  |

### bug-003 (BUG-003 — Validation failures return Spring's default 400 body, not `ApiError`), workflow status `done`, current stage `None`
Created 2026-11-12T07:22:59Z, updated 2026-11-17T05:28:54Z. Evidence: bug Status word is 'Closed'; reproduce: section found; fix-proposal: section found; regression-test: section found; implement: section found; verify: section found.

| Stage | Status | Approval | Note |
|---|---|---|---|
| triage | done | migrated |  |
| reproduce | done | not_required |  |
| fix-proposal | done | migrated |  |
| regression-test | done | not_required |  |
| implement | done | not_required |  |
| verify | done | migrated |  |

### bug-004 (BUG-004 — Completed and cancelled jobs still block a technician's calendar), workflow status `deferred`, current stage `reproduce`
Created 2026-11-12T07:22:59Z, updated 2026-12-08T14:05:05Z. Evidence: bug Status word is 'Deferred'; deferred: triage done, later stages not reached.

| Stage | Status | Approval | Note |
|---|---|---|---|
| triage | done | migrated |  |
| reproduce | pending | not_required | |
| fix-proposal | pending | pending | |
| regression-test | pending | not_required | |
| implement | pending | not_required | |
| verify | pending | pending | |

## Relative links that stop resolving (29)

Not edited (ADR-012 D3, D5); listed in `ai-sdlc/docs/path-map.md`.

* `.claude/skills/build-code-skill/SKILL.md`: `../../../pipeline/decisions/adr/ADR-004-map-errors-to-apierror-in-one-place.md`
* `sdlc-docs/knowledge/architecture/decisions/ADR-004-map-errors-to-apierror-in-one-place.md`: `../../bugs/bug-003-validation-error-contract.md`
* `sdlc-docs/knowledge/development/api-error-contract.md`: `../bugs/bug-003-validation-error-contract.md`
* `sdlc-docs/knowledge/development/api-error-contract.md`: `../decisions/adr/ADR-004-map-errors-to-apierror-in-one-place.md`
* `sdlc-docs/knowledge/development/booking-conflicts.md`: `../bugs/bug-001-booking-overlap.md`
* `sdlc-docs/knowledge/development/booking-conflicts.md`: `../decisions/feature-1-decisions.md`
* `sdlc-docs/state/workflows/bug-001/bug.md`: `../decisions/feature-1-decisions.md`
* `sdlc-docs/state/workflows/bug-001/bug.md`: `../features/feature-1-technician-availability.md`
* `sdlc-docs/state/workflows/bug-001/bug.md`: `../orchestration.md`
* `sdlc-docs/state/workflows/bug-001/bug.md`: `../rules/booking-conflicts.md`
* `sdlc-docs/state/workflows/bug-002/bug.md`: `../features/feature-1-technician-availability.md`
* `sdlc-docs/state/workflows/bug-002/bug.md`: `bug-001-booking-overlap.md`
* `sdlc-docs/state/workflows/bug-002/bug.md`: `bug-003-validation-error-contract.md`
* `sdlc-docs/state/workflows/bug-003/bug.md`: `../decisions/adr/ADR-004-map-errors-to-apierror-in-one-place.md`
* `sdlc-docs/state/workflows/bug-003/bug.md`: `../features/feature-1-technician-availability.md`
* `sdlc-docs/state/workflows/bug-003/bug.md`: `../features/feature-2-parts-reservation.md`
* `sdlc-docs/state/workflows/bug-003/bug.md`: `bug-002-job-time-range-validation.md`
* `sdlc-docs/state/workflows/bug-004/bug.md`: `../decisions/feature-1-decisions.md`
* `sdlc-docs/state/workflows/bug-004/bug.md`: `../features/feature-1-technician-availability.md`
* `sdlc-docs/state/workflows/bug-004/bug.md`: `../features/feature-2-parts-reservation.md`
* `sdlc-docs/state/workflows/bug-004/bug.md`: `../rules/booking-conflicts.md`
* `sdlc-docs/state/workflows/bug-004/bug.md`: `bug-001-booking-overlap.md`
* `sdlc-docs/state/workflows/feature-001/decisions.md`: `../bugs/bug-001-booking-overlap.md`
* `sdlc-docs/state/workflows/feature-001/decisions.md`: `../bugs/bug-004-non-scheduled-jobs-block-calendar.md`
* `sdlc-docs/state/workflows/feature-001/decisions.md`: `../features/feature-2-parts-reservation.md`
* `sdlc-docs/state/workflows/feature-001/decisions.md`: `../rules/booking-conflicts.md`
* `sdlc-docs/state/workflows/feature-001/spec.md`: `../bugs/bug-001-booking-overlap.md`
* `sdlc-docs/state/workflows/feature-001/spec.md`: `../bugs/bug-002-job-time-range-validation.md`
* `sdlc-docs/state/workflows/feature-001/spec.md`: `../bugs/bug-003-validation-error-contract.md`

## State between S2 and S3 (read before --apply)

S2 moves the records and flips the layout, but agents, skills, `AGENTS.md`, `CLAUDE.md`, the hook descriptions and Java comments
still name the old folders until S3 moves the framework files. Until then:
* Do not start a new feature, bug or ADR run. The spec, ADR and bug skills and ten agents write to `pipeline/features`,
  `pipeline/plans`, `pipeline/bugs`; the gates look in `sdlc-docs/state/workflows/<type>-NNN/`, so a new feature reports "no spec file".
* New product ADRs go to `sdlc-docs/knowledge/architecture/decisions/` and their "Features without ADRs" rows to the product index;
  framework ADRs stay in `pipeline/decisions/adr/` (config key `extra_adr_dirs`, removed in S3). The ADR skill still writes to the old index.
* `python scripts/pipeline.py paths --check` exits 1 under v2 (framework files name old roots); it is an S3 gate (ADR-012 D4).
* `next_id.py` prints v2 paths for new bugs and product ADRs while the bug skill text says `pipeline/bugs/`.
* `AGENTS.md`, the memory-sync hook description and `.pushscan-allow` name `pipeline/memory`; the memory tool itself reads the new folder.
* Deviations from the ADR text: no file is moved for `pipeline/validation/tester-agent/` (it has no tracked file); the three derived
  memory files (extracted store, sync.log, .sync.lock) are not moved, the hook rebuilds them; `pipeline/memory/.gitignore` stays and a copy is created in `sdlc-docs/memory/`.

Plan digest: e5013c4136389669 (HEAD eb9dafb). --apply refuses to run if the plan has changed since this report.
