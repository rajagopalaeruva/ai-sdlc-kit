# Fix loop 2, step A (A1 gate card, A2 task status, A3 stale checkpoint): design, DRAFT 1
Written by: framework session, 2026-12-13. Status: owner approved 2026-12-13 with answers 1 (findings key, workflow 0.5.0), 2 (Carried closed), 3 (state task); not independently reviewed. Findings: `FINDINGS-2.md`. Code read: `aisdlc_lib/card.py`, `state.py` (`_tasks`, `_task_findings`, `apply`), `workflows/feature.yaml` 0.4.0, run 2 artifacts via `git show demo/wo-list-filter:...` (read only).

## Root causes found
- Card parser (`card.py parse_findings`): reads fixed cells 2 item, 3 severity, 4 comment. Real tables differ: `ID|Item|Severity|Comment|Raised by|Resolution|Status` (reviewer), `ID|Severity|Item|...` (architect plan, F2-6), `ID|Item|Severity|Comment` 4 cells (design-review.md, code-review.md), and RV rows in tables with no Severity column (carried rows, F2-4). Rows with an unknown severity or fewer than 5 cells are dropped as "parse problems", so severities are lost (F2-2, F2-6). The result line still says "ready" while problems exist.
- Card reads the wrong file (`resolve()`): design-review reads the ADR tabs only, but the reviewer wrote `design/design-review.md` and `design/adr-recheck.md` (F2-9). review reads `plan.md` (feature.yaml says so) but the agent wrote `review/code-review.md` (F2-16). build reads no review table because the checker writes into `plan.md` section 6, and the stage declares only `product` output (F2-12).
- "0 run(s)" (F2-4): the count is written only by `state card-review`, which the orchestrator did not call after the reviewer ran.
- `decisions.md` is an `optional: true` output but the card reports it missing (F2-8). Output encoding is the console codec (F2-10, cp1252 crash on a diff with non-ASCII).
- Task status (F2-7, F2-15, F2-17): `_task_findings` needs Built (stage done) and Verified (test done), no command sets either, and the plan guide forbids the orchestrator editing plan.md.
- F1-3 recurrence: `apply()` refreshes an `auto:` checkpoint after every writer command, so a stale value must come from a state where `stage` is not the one being worked (example: after `approve` the current stage stays on the approved stage until the next `stage-start`). Not reproduced yet; step 3 below reproduces it on a scratch root before any fix.

## A1 Gate card
1. Parse by header name. Find the table header row (cells ID, Item or Question or Finding, Severity, Comment, Status, case-insensitive). Only tables that have a Severity column count as review tables. RV/DR rows in other tables are ignored, not parse problems. A row in a review table with an unreadable severity stays a parse problem (it names the file, row and value). `n/a` severity is accepted and counted as Minor.
2. Status: `Resolved`, `Rejected`, `Closed`, `Withdrawn` close a row ("Resolved, to verify" stays open, as now). `Carried` is counted in its own line ("Carried: n, not listed"), not as open, so rows the owner accepted at an earlier gate stop showing as open Majors (F2-16).
3. Findings sources per stage: new optional stage key `findings:` in the workflow definition, a list of folder-relative files or an `adr` marker. feature.yaml gets: requirements `spec.md`; workflow-planning `planning/workflow-plan.md`; design-review `adr` plus `design/design-review.md`, `design/adr-recheck.md`; plan `plan.md`; build `plan.md`; review `review/code-review.md`. Missing optional files are skipped silently. This is a workflow version change (see question 1).
4. Result line: `NOT READABLE (n parse problems)` when any parse problem exists, `NOT CHECKED (no review table found)` when none, `NOT READY` for Blockers or failed checks, and `ready for the owner to review` only with a clean parse and a table found. It never prints "ready" with parse problems.
5. `0 run(s)`: the line says "0 run(s) recorded (the orchestrator calls `state card-review` after each reviewer run)". The orchestrator and approval-gates text say to call it. No auto-count from review logs.
6. Skip `optional` outputs (decisions.md) when absent. Print stdout as UTF-8 (`sys.stdout.reconfigure(encoding="utf-8")` in the `card` command) and write files as UTF-8 already.
7. Plan template: the review table header is fixed as `ID | Item | Severity | Comment | Raised by | Resolution | Status` and the BA review log gets the same header (ba-agent and architect-agent guides, plan template). The parser still accepts any order.
Tests: new cases in `tests/test_card.py` for each real layout above (taken from the run 2 files), the carried status, the not-readable result, optional files, UTF-8 output.

## A2 Task status
1. New command `aisdlc.py state task <id> --task T-n --status Built [--root .]`. It edits only the Status cell (column 10) of that task row in `plan.md`, under the workflow lock, by exact row match, and prints the old and new value. Allowed: Todo or Doing to Built, and Built back to Doing. `Verified` is refused here (human only). Unknown task id, withdrawn task, or a plan without the table is an error.
2. `state approve` of a stage with `approval: true`: every task whose Stage cell is that stage (empty means `build`) and whose Status is `Built` becomes `Verified` (option a, owner decision). The output lists the ids. A task still Todo or Doing is left alone and listed, so `state check` stays honest.
3. Text: the plan guides say the orchestrator uses `state task`, not a hand edit; `state-and-audit.md` documents both commands.
Tests: Built set and refused values, row match with a Stage column, approve of test marking T-7..T-12 Verified, approve with an open task, `state check` green after test and review in a scratch replay of the feature-005 plan (via `git show demo/wo-list-filter:`).

## A3 Stale checkpoint
1. Scratch replay on a temp root with the same command sequence (spec-change, rework, approve), print `state resume` after each command, find which command leaves a checkpoint naming a done or reset stage. No repo files change in this step.
2. Fix the cause found and add a test. If it cannot be reproduced, report that to the owner with the replay output and stop; do not change code on a guess.

## Questions for the owner
1. Source files: add the `findings:` stage key (workflow 0.5.0, `migrate-workflow` for existing workflows, schema check accepts the key), or keep the file list inside `card.py` as a convention table with no version change? I recommend the key: it is where the workflow already says where artifacts live, and a missing file is then visible in the definition. Cost: a version bump and migration of old workflows.
2. `Carried` rows count as closed for the card, listed on their own line. Agree?
3. Command name `state task` (alternative `state task-status`). Agree?

Order: A1 and A2 and A3 in one working tree, one independent review, one full suite, then the owner decides the commit.
