# Run plan 3: feature flow, paging for technician jobs (DRAFT 3)
Written by: framework session. Read by: product session. Status: READY (owner approved the text and published `fw-run4` on 2026-12-13; results under "Owner decisions"). DRAFT 3 (owner agreed scenario, events and option (b) on 2026-12-13). Draft 2 had one independent review (1 Blocker = tag not created, 4 Major, 3 Minor); the text findings are fixed here. Not READY until: second review of draft 3 (owner asked for it), owner approval, and the tag `fw-run4` created and published by the owner. Everything marked "(proposed)" needs an owner decision.

Sections not repeated here are taken from `RUN-PLAN-2.md` unchanged (Commands, Stages and gates, Stop rules, "Publish before the run", "Push-range start check", "Git state" roles). Replace names as listed under "Differences from run plan 2".

## Premise check (F2-1; checked against the code on 2026-12-13, ServiceForge `framework/loop1-flow1` at `ee4e97c`)
Rule: before READY, every endpoint, class, file and command the scenario names is grepped, and the evidence is written here. A step the guard blocks (any `git push`, `git commit --amend`, port 8080) is marked "owner runs".
| Premise | Evidence | Result |
|---|---|---|
| `GET /api/technicians/{id}/jobs` exists and returns a bare list | `backend/src/main/java/com/serviceforge/controller/TechnicianController.java:37` `@GetMapping("/{id}/jobs")`, returns `ResponseEntity<?>` holding `List<Job>` (`getJobsForTechnician`) | true |
| It returns 404 with `ApiError` for an unknown technician | same file, `findTechnician(id).isEmpty()` then 404 | true |
| Existing tests pin the bare list shape (the F1-6 reviewer check must find them) | Shape pins (bare array read as a list): `Feature2RegressionHttpTest.java:72` (helper `jobsOf`), `:98` (`.size()` on the array), `:126`; `Feature3CompatibilityHttpTest.java:131`; `Feature3HttpSupport.java:72`; `Feature2PartsHttpPart1Test.java:515`. 404 cases that only break if the 404 body changes: `Feature2RegressionHttpTest.java:136`, `Feature3CompatibilityHttpTest.java:142` | true, 4 files plus 2 indirect users of the `listing()` helper (`Feature3HttpSupport.java:72`): `Feature3StatusChangeStateHttpTest` (8 uses) and `Feature3StatusChangeValidationHttpTest` (2 uses) |
| `GET /api/technicians` is also a bare list (not the scenario, risk of scope creep) | `TechnicianController.java:25` | true, out of scope |
| No `GET /api/jobs` list exists (the run 2 mistake) | `JobController.java:15` has only `@RequestMapping("/api/jobs")`; no `@GetMapping` hit on the class for a bare list | true, do not name it |
| Feature numbers 001, 002, 003, 005 exist as folders on this branch; 004 exists only on `demo/sla-tracking` | `sdlc-docs/state/workflows/` listing; `feature-005` is an untracked local folder holding only an ignored 242 KB `evidence/full-suite-raw.log` (`git ls-files` prints nothing); `demo/wo-list-filter` exists locally and on origin | true. Run 3 uses 006 (proposed). Re-check at start: the BA guide would offer the wrong number |
| The Kiro grep tool names and memory filter fixes are in the tag | `ee4e97c` (loop 2 part B): `grep_search`/`file_search`, `record.mjs` `isFeature` | true once the tag is created on `ee4e97c` or later |
The forced spec change names a job status filter: `backend/src/main/java/com/serviceforge/model/Job.java` has `private volatile JobStatus status;` (true; the enum values are read in `requirements`).
Still unchecked (the product session confirms at start): the Maven command that excludes `Feature2RestartHttpTest`, and the `usage-log.json` hook enabled in the IDE.

## Inputs (differences from run plan 2)
- Tag (proposed): `fw-run4`, on the commit the owner chooses in option (b). `fw-run2` and `fw-run3` already exist. The product session checks `git describe --tags`.
- Scenario (proposed): add paging to `GET /api/technicians/{id}/jobs` (`page`, `size`), response changes from a bare list to a paged shape with items and totals. Exact fields, defaults and limits are decided in `requirements` and approved by the owner. Why: one existing bare list, four test files plus two indirect users pin the old shape (F1-6, F1-12), small enough for one run. Owner may replace the scenario; then redo the premise check.
- Feature number (proposed): `006`, slug `tech-jobs-paging`. Passed explicitly: `aisdlc.py state init feature 6 --slug tech-jobs-paging`; `traceability --feature 6`.
- Branch (proposed): `demo/tech-jobs-paging`, cut from the tag. Base: as decided in option (b).
- ADR numbers: highest on this branch plus one. `ai-sdlc/scripts/aisdlc_lib/next_id.py adr` now scans other branches; the product session reports any collision it prints.
- Loops used for the feature flow: 2 of 3 before this run. Time-box (PLAN.md section 3): after run 3, go to flow 2.

## Rename table (apply to every reused section of RUN-PLAN-2)
| RUN-PLAN-2 says | Run 3 uses |
|---|---|
| tag `fw-run3` (annotated `cbe4d5a`, commit `1e95da3`) | tag `fw-run4` on `ee4e97c` (not created yet) |
| feature 005, `wo-list-filter`, `feature-005`, `traceability --feature 5` | feature 006, `tech-jobs-paging`, `feature-006`, `traceability --feature 6` |
| branch `demo/wo-list-filter` | `demo/tech-jobs-paging` |
| `FINDINGS-2.md`, finding ids `F2-n` | `FINDINGS-3.md` (same layout), ids `F3-n` for new findings; existing ids stay |
| "loops used so far: 1 of 3" | 2 of 3 |
| workflow 0.4.0 | `feature.yaml` 0.5.0 (`findings:` key per stage); write the version `state init` prints into PRODUCT-STATE; a different version is a finding |
| Known issues "fixed in `fw-run3`" | fixed in `fw-run4` (run 2 fixes plus loop 2) |
| PR #2, `demo/sla-tracking` (feature 004), ADR-016 to ADR-018 as run 1 numbers | not relevant to the numbering rule here: take the next ADR number printed by `next_id.py adr`; PR #3 (run 2) stays open and is not touched |
| Handoff and product-state copies | `PRODUCT-STATE.md` is overwritten for run 3 (keep run 2 text under a "Run 2" heading) |
Start checks add `python ai-sdlc/scripts/aisdlc.py stages --check` and `init --check`. Both must pass.

## Git steps that the owner runs (overrides RUN-PLAN-2 "Git state" and "Publish before the run")
The guard blocks `git push` in every form, including `--dry-run`. Where RUN-PLAN-2 has the product session run a push command, the owner runs it and the product session reads the output.
- Publish (owner): the tag `fw-run4` is created locally by the framework session (owner decision 2026-12-13) as an annotated tag on `ee4e97c`; the owner publishes it. Steps 3 (strict scan), 4 (`git push --dry-run origin framework/loop1-flow1 fw-run4`, then the real push), 5 (`git remote set-head origin framework/loop1-flow1`), 6 (verify). Step 2 uses `git fetch` and `git log origin/framework/loop1-flow1..fw-run4`; the list must show only the loop 2 and framework commits.
- First push of `demo/tech-jobs-paging` (item 7): the OWNER runs `git push --dry-run origin demo/tech-jobs-paging`, then `git push -u origin demo/tech-jobs-paging`. The product session does not run the dry run (F2-18).
- R2 push (item 9): owner runs `git push origin demo/tech-jobs-paging`.
- Product session never runs any push command. It runs `git fetch`, `git switch -c`, `git rev-list`, `git log`, `pipeline.py push --strict`.
- Results of the publish go under "Owner decisions" before the product session starts.

## Memory sources (owner answer Q4, F1-14)
`feature-003` `decisions.md` (the only one of 003 to 005 on this branch) is not listed in `sdlc-docs/memory/config/extract-sources.json` (only feature-001 and feature-002 are); 004 and 005 are not sources either and exist only on other branches. The product session adds the sources in the project config on its own branch (the framework fix only removed the feature-number validation block). The memory-retrieval check (run plan 2, forced event 7) uses `--features 1,2,3,all` (4 and 5 would be absent here; the form `1,2,3,4,5,all` is documented in the architect guide). On this branch only features 001 to 003 have `decisions.md` (004 exists on `origin/demo/sla-tracking`, 005 on `origin/demo/wo-list-filter`). The product session picks one decision from `feature-003`, asks for it by name, and records whether the architect used `grep_search` or opened the whole file.

## Fix checks for this run (what loop 2 changed; record "worked", "failed" or "not exercised" with evidence)
- Gate card: stage names its review file, header-name parsing, "not readable" is never "ready", UTF-8 output, run count, `Carried` findings closed and shown on their own line (A1).
- `state task <id> --task T-n --status Todo|Doing|Built` by the developer, and `approve` marking that stage's Built tasks Verified and listing open ones (A2).
- `resume` WARNING on a stale checkpoint; `audit` and `metrics` refresh an `auto:` checkpoint (A3).
- Owner runs `git push --dry-run`; push-review report omits author emails; pull-request text for an R2 scan trip; Maven detached with a bounded wait and the sub-agent time limit (A4).
- Usage log sums all sessions in the workflow date range, gap rule, `- Credits:` line in `metrics.md` per stage (A5).
- Memory features filter, ADR number scan, traceability counts each id once, `status` phase at test, architect `grep_search` (F1-14, F2-5, F2-13, F2-14, F1-2).
- Recheck F1-2 once more: the architect must find the decision without opening the whole file. If Kiro permission rules block `grep_search` under a narrow read scope, log it (open possible from the review).

## Known issues the run should not report as new
Everything fixed up to the new tag. Still open or deferred: F1-1, F1-7 (`Feature2RestartHttpTest`, port 8080, test excluded), F1-8, retrieval logging, `audit.md` source, `gh` guard rule and PR-from-flow (owner edits), `push.py` author-email check (unanswered), Kiro permission rules vs `grep_search` (unverified), IDE test of the search tools (only kiro-cli v2 was tested). Deferred to the end of the final stage, not for this run: usage-log credit split (main, delegated, auxiliary) and the sub-agent cost demo.

## Forced events (differences from run plan 2)
Events are numbered as in run plan 2.
1. Spec change (changed): after `plan` is approved and before `build` starts, the owner asks for: an optional `status` filter on the jobs list (values of `JobStatus`: SCHEDULED, COMPLETED, CANCELLED), and a maximum for `size` (value decided in `requirements`). Demo data: technician 3 has 4 seeded jobs (5 after one booking); technician 1's 2 jobs are all SCHEDULED, so a status filter shows nothing there. To exercise the filter, first move one job of technician 3 to another status through `JobStatusController`. Same procedure and checks as run plan 2 event 1 (`state spec-change`, redo the stages in order, `rework_cycles` of `requirements` is 1, "cycle 1 of 2").
2. Stage-order refusal and 3. rework cap (conditional): both worked in run 2 (FINDINGS-2 fix-check rows "F1-10 stage-order refusal" and "Spec change and rework cap 2"), and loop 2 did not touch that code. Repeat them on a scratch root only if the product session sees a stage-order or cap problem in the real run; otherwise record "not repeated, worked in run 2".
4 to 8: unchanged from run plan 2 (Stage column, gate card, metrics, memory-retrieval check, delivery). In event 7 use `--features 1,2,3,all` and note whether the architect used `grep_search` instead of opening the whole file.

## Owner decisions
- 2026-12-13: scenario = paging on `GET /api/technicians/{id}/jobs` (agreed with the recommendation).
- 2026-12-13: forced events as above (event 1 replaced, events 2 and 3 conditional).
- 2026-12-13: option (b) = tag `fw-run4` on `ee4e97c`, no merge into `main` first; base `framework/loop1-flow1`, owner publishes branch and tag with the steps in run plan 2 "Publish before the run" (tag name `fw-run4`, WARN handling as decided there). Owner decision 2026-12-13: the framework session creates the tag locally (annotated, on `ee4e97c`); the owner publishes it.
- Publish results (steps 2 to 6, 2026-12-13, the owner ran them and pasted the output; the framework session checked the local refs). Step 2 listed 2 commits (`ee4e97c`, `ca10312`), both framework commits. Step 3 strict scan: BLOCK 0, WARN 1 (`Email address`, `ai-sdlc/scripts/tests/test_s2.py:101`, the fixture value `t@example.invalid` in a `git -c user.email=` argument). Strict mode exits 1 on a WARN; the owner pushed on the non-strict pre-push result (BLOCK 0, PASS). The earlier "Allow file changed" WARN did not appear. Step 4: the dry run named only `framework/loop1-flow1` (`1e95da3..ee4e97c`) and the new tag `fw-run4`; the real push the same. Step 5: `set-head` done. Step 6: `git ls-remote --tags origin fw-run4` printed the annotated tag object `f12d692`; `git symbolic-ref refs/remotes/origin/HEAD` printed `refs/remotes/origin/framework/loop1-flow1`; `git rev-list --count origin/framework/loop1-flow1..fw-run4` printed 0. Locally `fw-run4^{commit}` and `origin/framework/loop1-flow1` are both `ee4e97c`. The product session start checks can run now. Open: the fixture email WARN will show in later strict scans (a reviewed `.pushscan-allow` entry or a changed fixture is an owner choice, not done).
