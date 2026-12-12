# Findings 3: feature flow run 3
Written by: product session during the run. Read by: framework session.
Run plan: `RUN-PLAN-3.md`. Framework tag: `fw-run4` (`ee4e97c`). Date: (product session fills in).
Seed: findings of runs 1 and 2 are in `FINDINGS-1.md` and `FINDINGS-2.md`; the rehearsal catalogue is `ServiceForge/ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md`. Add only new findings (id `F3-n`), or a status change for an existing id.

## Decision of the product session
(written at the end of the run: continue or stop, with reason)

## Fix checks (loop 2 fixes in fw-run4)
Each row: worked / failed / not exercised, with evidence.
| Fix | Result | Evidence |
|---|---|---|
| Gate card (A1): review file named, header-name parse, never "ready" on a parse problem, UTF-8, run count, Carried line | | |
| `state task` and approve marks tasks Verified (A2) | | |
| `resume` warning on stale checkpoint, `audit`/`metrics` refresh (A3) | | |
| Owner runs `git push --dry-run`; push-review omits emails; R2 scan text (A4) | | |
| Maven detached with bounded wait, sub-agent timeout rule (A4) | | |
| Usage log across sessions, gap rule, `- Credits:` line per stage (A5) | | |
| Memory features filter, ADR number scan, traceability once per id, `status` phase at test (F1-14, F2-5, F2-13, F2-14) | | |
| F1-2 architect search (`grep_search`) in the memory check | | |
| Forced event 1: spec change with status filter and size cap | | |
| Events 2 and 3 (scratch checks): repeated or "not repeated, worked in run 2" | | |

## Findings
| id | stage | what happened | evidence | sev | proposed fix | tag that includes it |
|---|---|---|---|---|---|---|

## Framework session triage (filled in by the framework session)
| Id | Decision (fix now / defer / not a bug) | Fix reference | Tag that includes it |
|---|---|---|---|
