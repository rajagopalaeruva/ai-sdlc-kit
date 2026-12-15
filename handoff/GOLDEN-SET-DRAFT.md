# Retrieval golden set, DRAFT 1 (2026-12-14, not reviewed)

Purpose: measure retrieval quality for the memory pipeline (JSON and Qdrant stores). About 10 queries; tune on 6, hold out 4; a node test checks recall and must-not violations against a threshold (proposed in section 3).

How the expected ids were chosen: from the source documents (decision logs, ADR index, rule files, bug records, audit logs) read through the extracted store `sdlc-docs/memory/memory_store.extracted.json` (145 records at `d8f941f`). Ids were NOT taken from retrieval output, so the set does not reward whatever the ranker already returns.

## 1. Common parameters

- namespace `serviceforge:main:dev`.
- as-of `2026-12-15` for every query. The replay default `2026-11-12` rejects every record dated later (ADRs 016 to 024, audit logs, bug-005), so it cannot be used for these queries. Finding to confirm: the CLI default as-of is a replay premise, not today.
- budget 500 tokens (the shipped ceiling).
- features: `1,2,3,all` for feature-design and bug queries; `all` only for migration, discovery and framework queries (their records are tagged `fall`).

## 2. Queries

| # | Kind | Split | Query text | Must have | Must not | Why |
|---|---|---|---|---|---|---|
| G1 | feature design | tune | Reserve parts for a booked job without breaking the technician's booked slot and travel buffer | `mem-x-f1-buffered-interval-detection`, `mem-x-f1-standard-travel-buffer-per-job-is-45-minutes`, `mem-x-rule-booking-conflicts` | `mem-x-f1-overlap-detection-compares-exact-start-times-not-intervals` (superseded) | The smaller demo task (Feature 2 booking conflicts). Source: feature-001 `decisions.md`, `booking-conflicts.md`. |
| G2 | feature design | tune | Two requests reserve the last units of the same part at the same time | `mem-x-adr-001`, `mem-x-f2-all-parts-state-is-reached-through-one-service-under-one` | `mem-x-adr-020` (paging, unrelated). `mem-x-adr-003` was a hard must-not and was DROPPED 2026-12-14 (owner agreed): it is noise, not a misleading record. The output now shows an informational count of returned records that are neither must-have nor optional. | Concurrency rule of Feature 2. Source: ADR-001, feature-002 `decisions.md`. |
| G3 | feature design | tune | New endpoint must return an error body for invalid input and unknown ids | `mem-x-rule-api-error-contract`, `mem-x-adr-004` | `mem-x-adr-006` (Python tooling) | Error contract. Source: `api-error-contract.md`, ADR-004. |
| G4 | feature design | HOLD OUT | Add a job status change that must stay consistent with parts reservations | `mem-x-adr-016`, `mem-x-adr-001` | `mem-x-adr-024` (paging filter), `mem-x-adr-017` (HARD: same feature, hand validation of the status body) | Feature 3 extends the Feature 2 lock. Source: ADR-016. |
| G5 | bug history | tune | Booking accepted although end time is before start time | `mem-x-bug-002` | `mem-x-bug-005` (CORS) | Source: `bug-002/bug.md`. |
| G6 | bug history | HOLD OUT | Cancelled or completed jobs still block the technician's calendar | `mem-x-f1-only-scheduled-jobs-occupy-a-technicians-calendar-slot`; optional: `mem-x-bug-004` (status `proposed`, not counted; if the default query drops it, log a finding) | `mem-x-bug-002` | Source: `bug-004/bug.md`, feature-001 `decisions.md`. |
| G7 | discovery | HOLD OUT | Baseline approval and commit stage of a repository discovery run | `mem-x-audit-discovery-002-002`, `mem-x-audit-discovery-002-003` | `mem-x-audit-migration-001-011` (cutover) | Run with `--include-history`: all `discovery-002` records are `superseded`. Second check: without `--include-history` neither must-have id may appear. Weakest query of the set. |
| G8 | migration | tune | Spring Boot major upgrade: proof of concept build, rollback tag and test baseline | `mem-x-audit-migration-002-003`, `mem-x-audit-migration-002-006` | `mem-x-audit-migration-003-006` (React) | Source: `migration-002/audit.md`. |
| G9 | migration | tune | Angular to React migration: end-to-end parity and API base URL | `mem-x-audit-migration-003-006`, `mem-x-audit-migration-003-004` | `mem-x-audit-migration-001-003` (Java 21 PoC) | Source: `migration-003/audit.md`. |
| G10 | migration | HOLD OUT | Cutover approval, migration record and tag after the pull request | `mem-x-audit-migration-001-011`, `mem-x-audit-migration-002-011`, `mem-x-audit-migration-003-013` | `mem-x-bug-001` | Source: the three `audit.md` cutover entries. |

Split: tune G1, G2, G3, G5, G8, G9; hold out G4, G6, G7, G10 (one per kind except the second migration query, which is tune).

## 3. Proposed pass rule (for review)

- Per query: recall of must-have ids inside the 500-token block; any must-not id in the block is a failure.
- Set: mean recall at least 0.8 on tune and on hold out; zero must-not violations; hold-out recall may not fall more than 0.1 below tune (overfit check).
- Run on JSON and Qdrant; Chroma ignored.

## 4. Decisions (owner agreed to the recommendations, 2026-12-14)

1. G7 stays with `--include-history` plus a second check that default mode hides the ids; G6 uses the current f1 decision as must-have and `bug-004` as optional.
2. As-of: the replay default stays; golden queries carry `--as-of` explicitly. Check what as-of the stage-start hook uses (if it is the replay date, injection hides later records: a bug for the experiment). Done during `design-check`.
3. Migration queries stay on audit records, marked weak. If held-out G10 scores low, that is the evidence to extract decisions from `assessment.md` and `cutover.md` later.
4. Two hard must-nots: G2 (`adr-003`) and G4 (`adr-017`). The other eight stay unrelated.

Original open points (kept for the record):

1. G7 and G6 depend on records whose status is `superseded` or `proposed`. Should the set test them as written (so the finding shows), or should I swap them for current records?
2. The CLI default as-of (`2026-11-12`) hides all later records. Keep it as a replay premise and pass `--as-of` explicitly, or add a `today` default for non-replay queries?
3. Some audit records are low value (importance 1, status lines). The migration queries rely on them because migration has no ADRs. Acceptable, or should migration decisions be extracted from `assessment.md` and `cutover.md` first (more work, better test)?
4. Must-not choices are deliberately unrelated records. Add harder must-nots (same feature, wrong decision)? That makes the set stricter but needs your judgement on each.
