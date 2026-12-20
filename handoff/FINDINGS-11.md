# Findings run 11
Format: F11-n, severity P1-P3, stage, evidence.

## Session start
- guard-selftest PASS; state check feature-001 STATE OK; init --check INIT OK (74); VERSION fw-final11; branch demo/habits; git status: only sdlc-docs/knowledge/discovery/, sdlc-docs/run-plan-11.md, sdlc-docs/state/ untracked (run-plan-11.md is the expected copy).
- Meter at requirements start: usage-log --session sess_4de59a13-... wrote 0 turns (no finished turn yet). Total 0 of cap 75.

## requirements
- Stage done via ba-agent (sub-agent, delegated 1.68 credits). Meter after stage: 2.46 (main 0.78, delegated 1.68). Total 2.46 of cap 75; next checkpoint 25 not near.
- F11-1 P3: ba-agent sub-agent session has no shell (read, search, write only), so it could not run lint_spec.py or gate. Product session ran them: lint_spec OK (17 FR, 9 AC). Developer gate FAILED as expected (spec In Review, no ADR, no plan).
- F11-2 P3: state card feature-001 --stage requirements prints Result NOT CHECKED and does not list AC and EC ids (run plan check 2 expects them). Reviewer-agent requirements review has not run yet; ids may appear after card-review.
- F11-3 P3: usage-log reports 0 finished turns; credits only appear on the "Not in a finished turn yet" line.
- Spec added by BA beyond Appendix A (for owner veto): FR-11 (rejected request leaves store unchanged), NFR-1 (50 concurrent requests), assumptions A-3..A-5 / Q-1..Q-3 (char count not bytes; validation before duplicate; invalid JSON gives 400 "name is required").
- F11-4 P3 (requirements): 'state approve' warned that no audit entry existed and the card was NOT CHECKED (F7-5 warning seen, works). It also left spec.md Status 'In Review'; state check now fails until the owner sets Status Approved and the sign-off row. Audit entry added after the approve.

## workflow-planning
- user-stories skipped on owner's word (state skip ok). Architect agent had no shell either (F11-1 family). Plan: sdlc-docs/state/workflows/feature-001/planning/workflow-plan.md. Open questions: Q-1..Q-3 still Open in an Approved spec; AC-9 reset choice left to ADR.

## adr
- workflow-planning approved (WARNING NOT CHECKED printed, F7-5 ok). ADR-016 (lock + sync handlers), ADR-017 (manual parse, one ApiError), ADR-018 (cleanup via DELETE) proposed. Architect had no shell. Open Q-4 (unknown route 404/405 body) default: leave unchanged.

## design-review (sub-agent cost demo, check 5)
- Meter before dispatch 7.76 (checkpoint 25 not near; estimate ~3). After the reviewer-agent call and card: 9.96 (main 3.51, delegated 6.45). Reviewer call added delegated 1.75 (4.70 to 6.45) and main about 0.45.
- metrics.md after 'state metrics' + 'state credits' : see below.
- F11-5 P2: reviewer-agent (maker of design-review, checker null in feature.yaml) was one sub-agent call, not a separate checker sub-agent; no sub-agent event or 'Sub-agents: n' line was found in metrics.md after state metrics (grep for Sub-agent|delegated returned nothing before state credits). Check 5 comparison with usage-log pending the credits block.
- Review result: 2 Blocker (one defect: async body read vs sync handlers, ADR-016/017), 3 Major, 1 Question (Q-4), 11 Minor. Card: NOT READY FOR APPROVAL. Reviewer had no shell (F11-1 family).
- F11-6 P2: metrics.md blocks show 'Credits: unavailable' for every stage and no 'Sub-agents: n, delegated credits x' line. 'state credits' appended a table (workflow-planning 1.82, adr 2.54, design-review unavailable, total 7.66), computed from finished turns only; usage-log shows 0 finished turns because the product session turn is still open. Check 5 cannot be compared until the turn ends. Meter delta for design-review (delegated 1.75) is the only reading.

## adr rework 1
- Spec rows A-3..A-5, Q-1..Q-3, RV-1..RV-3 updated by product session on owner's word (lint OK). Owner answered Q-4: 405 on habit paths covered by FR-10. Architect reworked ADR-016/017/018 (async dependency reads body, sync route def; per-app store; barrier race test; path-scoped 405 handler). New open: Q-5 (code for 405; default NOT_FOUND) and id '007' default (= 7). Meter before dispatch 11.18.

## spec change v0.2
- Owner: Q-5 fourth code METHOD_NOT_ALLOWED; Q-4 into spec; '007' gives 404 (taken literally from 'yes' to 'should it instead give 404?'). state spec-change (cycle 1 of 2 on requirements) returned requirements to ba-agent. BA added FR-18, AC-10, changed FR-8/10/11, AC-6; no shell again. ADRs 016-018 now need alignment (ADR-017 said 007 = id 7; codes list).
- Owner reversed 007: id 7 (default). BA edited unapproved spec v0.2 in place (no new rework cycle); lint OK. HEAD/OPTIONS included in FR-18 (my suggestion, owner accepted by 'can you suggest').
- F11-7 P2 (spec-change): after spec v0.2 approve the pipeline sits at user-stories and every later stage is pending again (spec-change design). Skipped user-stories again; workflow-planning re-run by stage-start/stage-done with no change (card version v1, same hash f0b75909) and needs a fresh owner approval. Costs an extra gate for an unchanged artifact.

## checkpoint 25 (stop before design-review attempt 2)
- Meter 23.29 (main 8.89, delegated 14.39). Design-review call estimate 2-4 (first call 1.75 delegated + ~0.5 main; ADR rework calls 2.5-3.7) puts total at 25.3-27.3, above checkpoint 25: stopped before the call per F10-6 rule. Check 6 so far: no call started over a checkpoint. Credits used in finished turns: 20.07.
- ADR aligned to v0.2 (ADR-017, _index; ADR-016/018 history rows). Owner items: DELETE /api/habits/ trailing slash 307 vs spec 'empty id = 404'; HEAD/OPTIONS behaviour unverified (tester); plan WR-7 wording.
- Owner chose A at checkpoint 25: continue to design-review attempt 2 (call started above checkpoint on owner's word).

## design-review attempt 2 (check 5, check 6)
- Meter before call 24.02 (above checkpoint 25 after estimate; call started on owner's word 'A'). After stage 27.34 (main 10.02, delegated 17.32). Reviewer call delegated +2.93.
- Card v2: 0 Blocker, 1 Major (ADR-017 DR-9: DELETE /api/habits/ gives 307 not 404), 6 minors open, 8 resolved. 'ready for the owner to review'. Reviewer had no shell.
- Check 5: metrics.md 'credits block 2' (finished turns only, 10 turns, 23.66 used): requirements 5.12, adr 3.14, design-review 12.88, total 23.68. usage-log meter 27.34 includes 3.68 of the open turn. No 'Sub-agents: n, delegated credits' line exists in metrics.md (F11-6 stays). Sub-agent calls are visible only as the 'delegated' split of the session meter, not as events per stage.
- F11-8 P3: card-review refused before 'state card' was re-run after the stage's artifact changed (message clear, works as designed).

## adr rework 2 (last cycle)
- F11-9 P3: architect dispatch returned 'Sub-agent execution failed: high load' but the ADR edits had landed (DR-9 route, DR-10, ADR-016 DR-6/7 resolutions present); meter delegated rose 17.32 to 18.79 for the failed call. Checked the files before re-dispatching (F8-12 style), no second call. Meter 30.09 before design-review attempt 3. Rework cycle for adr now 2 of 2: another rework needs --override.

## design-review attempt 3 (check 5)
- Meter before call 30.09, after 33.02 (main 12.38, delegated 20.65). Reviewer call delegated +1.86. Card v3: 0 Blocker/Major/Question, 3 Minor open (the n/a check rows ADR-016 DR-5, ADR-017 DR-8, ADR-018 DR-4), 11 resolved. Reviewer read Starlette source in backend/.venv: explicit /api/habits/ route wins before the slash redirect.
- Check 5 totals for design-review across 3 attempts: usage-log stage row 17.05 (6 turns), state credits block 3 appended. Delegated share of meter 20.65 total for the run so far (all stages). Still no 'Sub-agents: n' line in metrics.md (F11-6).

## plan
- Architect (no shell) wrote plan.md v0.1: 15 tasks, 3 units (T-v1..T-v3 verification tasks). Product session ran 'pipeline.py plan --feature 1': PLAN COVERAGE OK (15 tasks, 18 Must FR, 3 ADRs). Card: ready for owner, 4 open questions (RV-1..4). Entry gate Planner PASS.
- Tag convention chosen by planner (check 3, to be confirmed by tester): pytest 'def test_F1_AC_n_...' in backend/tests/test_*.py; Vitest title 'F1-AC-n ...' in frontend/src/*.test.jsx; Playwright title 'F1-AC-n ...' in e2e/tests/*.spec.js. traceability reads tester_write_paths and regex F1[_-]AC[_-]n, so F1_AC_1 does not match AC-10. Not yet run.
- Plan call: meter 33.68 -> 38.56 (delegated +3.97, main +0.9). Next checkpoint 45 (after build).
- plan approved by owner (RV-1..4 resolved in plan.md by product session on owner's word). state approve printed the Status warning; gate Developer FAILS only on plan Status 'In Review' (owner sets it).

## checkpoint 45 (stop before build U-1)
- Developer gate PASSED, plan Status Approved by owner, state check OK, build stage started. Meter 40.31 (main 15.69, delegated 24.62). Estimate for U-1 (API: 7 tasks incl. spike and tests) 5-8 credits (plan call 4.9, architect rework 3.7) puts total at 45.3-48.3, above checkpoint 45: stopped before the call (F10-6). Check 6: no call started over a checkpoint without the owner's word, except design-review attempt 2 which the owner approved (A).

## build U-1
- Developer-agent (had a shell this time: ran uv run pytest, check 4 backend OK, no guard refusal) built U-1: 64 passed, 1 warning. I re-ran: 64 passed. Meter 40.31 -> 44.06 (delegated +2.61, main +1.14). Files: backend/app/{main,errors,store}.py, backend/tests/{conftest,test_habits_*}.py.
- Deviation: GET and POST /api/habits share one route (Starlette reports Allow from the first partial match only). T-v1 observations: FastAPI 0.168.3, Starlette 1.11.2; HEAD /api/habits/1 405 Allow DELETE; GET /api/health/ 307. T-v2 and T-v3 not run yet. traceability not run yet.
- F11-10 P3: sdlc-docs/memory/ appeared as untracked (memory plan says OFF); to check before commit.
- U-2 dispatch: meter 44.06 plus estimate 3-4 passes 45; continuing on the owner's 'A' (reported at each unit).

## build done (checks 3, 4)
- Meter after build 49.17 (main 18.32, delegated 30.85). U-2 +2.4, U-3 +2.7 (meter 46.43 to 49.17). Checkpoint 45 crossed during U-2 on the owner's A; checkpoint 60 not reached. Stop line 70.
- Check 4: developer-agent ran uv run pytest, npm test, npm run build, npx playwright test: no guard refusal. I re-ran all four: pytest 64 passed, vitest 8 passed (2 files), build ok, playwright 2 passed (1 worker). Ports 18000 and 15173 only (netstat: TIME_WAIT only, no listeners, nothing on 8080).
- Check 3: 'pipeline.py traceability --feature 1': IDs 13, all with a tagged test, 9 test files scanned, TRACEABILITY OK. Tag convention F1_AC_n / F1-AC-n works on pytest, Vitest and Playwright titles (first run of the F6-5 code on this repo).
- F11-11 P2: the same developer-agent wrote T-7 (page) and T-8 (Vitest) although the plan assigns T-8 to an independent test writer; it reported it. Tester stage must review those tests.
- F11-12 P3: one unconfirmed Playwright ECONNREFUSED on 15173 on a cold start when piped; passed on rerun (3 runs plus mine).
- F11-13 P3: GET and POST /api/habits share one route (Allow header from first partial match); App.test.jsx logs an act() warning.
- build: plan tasks T-v1,T-1,T-2,T-3,T-7,T-9 were left Todo by the developer (state check flagged them); product session set them Built and wrote the T-v1/T-v3 observations into plan.md section 4 (plan file edited after approval: record). F11-14 P3: developer-agent does not run 'state task'.

## test (checkpoint 60 crossed)
- Meter before the tester call 51.14 (estimate 5-8, expected 56-59); after 64.34 (main 21.30, delegated 43.03). Tester call delegated +12.18, main +1.0. The estimate was wrong by about 2x: checkpoint 60 crossed WITHIN the call, not before it (the F10-6 rule only checks before the call; a stage's real cost can exceed the estimate). Stop line 70: 5.66 left.
- Test result I re-ran: pytest 148 passed, vitest 24 passed (3 files), traceability OK (13 ids, 12 files), playwright 2 passed (tester). Servers stopped, no 8080. backend/app has no lasting change from T-v2.
- D-1 Major: T-6 store barrier tests pass with a no-op lock (5 of 5), so ADR-016's claim 'barrier tests prove the lock' is false. Tester added test_habits_lock_proof.py (3 tests, fail without lock, pass with it). Minors N-1..N-5 (incl. N-5: developer wrote T-8).
- F11-15 P2: the gate card for 'test' reads NOT CHECKED (no review table found): the tester's defect table (D-1) is in test-report.md, which the card does not read, so the card shows 0 Majors although one is open. state check PASS, traceability PASS.
- F11-16 P2: cost estimates from earlier stages (reviewer 2-4, tester 5-8) were low for the tester; the credits estimate for 'review' should assume 8+.
- Owner: 'B 100 cap' (written): cap raised to 100. Product session proposes stop line 95 and checkpoints 80 and 90 (owner to veto). test approved.

## review (check 5, check 6)
- code-review-agent (sub-agent, read-only, no suite run): 0 Blocker, 1 Major (RV-5), 3 Minor (RV-6, 7, 9), 2 Question (RV-8, RV-10). Written to review/code-review.md and appended to plan.md (the card counts both: Majors/Questions shown twice, plan/ and code-review/ rows duplicate).
- RV-5 CONFIRMED by me: POST /api/habits with 100000 '[' ... 100000 ']' returns 500 Internal Server Error (RecursionError in request.json()), no error body. Real defect in backend/app/main.py read_body (catches only ValueError).
- Meter before review 65.57, after review call and card 67.62 (main 23.44, delegated 44.17). Review call delegated +1.14, main +0.9. Far below the tester call (+12.18). Check 5: usage-log.md stage rows after the review turn: build 1.01, plan 6.50, test 23.99 (stage rows hold whole turns, so product-session turns are attributed to the stage in progress: the tester sub-agent cost lands in the 'test' row); metrics.md credits block 4 appended. Delegated figures agree with the meter; the stage rows do not separate main from delegated and there is still no 'Sub-agents: n' line (F11-6).
- F11-17 P2: 'state approve test' ran while tasks of test were not Built; tasks were then set Built after the approve, so no task is ever Verified and 'state check' now FAILS ('test is done but no plan task of a done stage is Verified'); a re-approve needs --accept-not-ready with the owner's reason. Cause: product session set task statuses after the approve (developer/tester agents do not run 'state task', F11-14). Order for a next run: set Built, then approve.
- Card for review: NOT READY FOR APPROVAL (state check FAIL; 2 Major rows = RV-5 twice).

## build rework 1
- Developer fixed RV-5 (catch RecursionError), retagged barrier tests (RV-6), renamed health test (N-1): pytest 149 passed, traceability OK. I added the ADR-016 clarification row (RV-7) on the owner's word. Meter 71.63 (main 26.86, delegated 44.77), developer call delegated +0.6. Developer did not run the new test against old code. test stage restart: narrow tester brief (estimate 4-6, next checkpoint 80).

## test attempt 2
- Narrow tester call: delegated +1.84 (44.77 to 46.61), meter 74.39 (main 27.78, delegated 46.61); checkpoint 80 not crossed. Attempt 1 (broad, 12.18) vs attempt 2 (narrow, 1.84): scope in the brief drives the cost, not the stage. I re-ran pytest 149 passed. Tester: vitest 24, playwright 2, build ok, traceability OK, RV-5 regression fails on old code and passes with the fix, D-1 resolved (attempt-1 evidence plus retag). State check PASS (tasks Built before approve this time, F11-17 order).

## review attempt 2
- Code-review-agent (narrow): 0 open Blocker/Major, RV-5/6/7/10 Resolved, RV-8/9 Carried (owner-accepted), new Minor RV-11 (ADR-016 wording said sync def; fixed by me on the owner's word, lines 54, 63, 109). Review call delegated +1.86 (46.61 to 48.47), meter 79.72 after card (main 31.25, delegated 48.47), under checkpoint 80 by 0.28; stop line 95.
- F11-18 P2: my own PowerShell edits corrupted text twice: (1) backtick-a/t in a double-quoted string turned 'async' into 'sync' and tab in the ADR row (RV-11 came from that); (2) Set-Content (Windows PowerShell 5, ANSI) wrote plan.md with 0x97 so 'state check' failed with UnicodeDecodeError. Repaired by re-encoding plan.md to UTF-8; no other file was invalid. Lesson: use UTF-8 writers and single-quoted strings.
- F11-19 P3: code-review-agent's first update script emptied the RV table rows in code-review.md and plan.md; it rebuilt them from memory and told me. Contents compared by card: 0 open, 6 resolved, 4 carried.

## checkpoint 80 (stop before commit)
- review approved; T-12 set Built (state check OK). Meter 81.75 (main 33.28, delegated 48.47): checkpoint 80 crossed by the two approval turns in the product session (main +2.0), no sub-agent call. F11-20 P2: main-session turns (approve, card, metrics) cost 1 to 2 credits each and are about 40 percent of the run (33.28 of 81.75). F11-10: sdlc-docs/memory/sync.log is a memory-hook error log (ENOENT extract-sources.json, 13:18 onward): memory is OFF, a hook still runs; not for the commit.

## commit
- C 5f2a110 (54 files, developer-agent, no guard prompt on git commit), R1 9b63d32 (state.json, state.md, audit.md, metrics.md; my git commit returned exit -1 in the foreground, commit existed: F8-12 known). 2 commits ahead of main. delivery record, stage-done, approve ok, state check OK. guard-allow.log and trace.log stayed untracked.

## push-review
- git-push-review-agent: 'pipeline.py push --range main..HEAD --strict' PASS (0 block, 0 warn), 2 commits, 57 files, hooksPath .githooks, base main equals origin/main (0 0). No push, no report file written (guide asked: report returned). Owner step: git push --dry-run origin demo/habits, push, git ls-remote.

## checkpoint 90 (stop before pull-request call)
- Owner pushed demo/habits. git ls-remote origin demo/habits = 9b63d324... = HEAD (R1). pull-request stage started. Meter 88.36 (main 38.91, delegated 49.45); developer-agent call estimate 3-5 puts the total at 91.4-93.4, above checkpoint 90, so stopped before the call. Stop line 95.

## pull-request (check 7 partial)
- Owner chose A at checkpoint 90: developer-agent call delegated +0.46 (49.45 to 49.91). Meter 91.24 (main 41.33, delegated 49.91). Product turns now 45 percent of cost.
- F11-21 P3: 'gh auth status' succeeded (login rajagopalaeruva, repo scope) although origin is a LOCAL bare repo: the guide's gh branch (give 'gh pr create' command) would point at a wrong remote. Recorded pr-status prepared; the gh create command in the agent's report must not be run.
- F11-22 P3: guide step 1 requires 'git status --porcelain' to list only state.json, state.md, audit.md; this repo also has metrics.md modified and untracked run files (findings, product-state, run-plan, memory/, knowledge/discovery/, guard/trace logs). Agent reported, did not fix. PR text said '13/13 acceptance criteria'; ids are 10 AC + 3 EC; corrected by me.
- State: delivery base main, pr-status prepared, pull-request stage-done. Awaiting owner approval of the PR text (sdlc-docs/state/workflows/feature-001/pull-request.md).

## final (run 11)
- Workflow feature-001: done. state check STATE OK; init --check not re-run at the end (INIT OK at start). Commits on demo/habits: C 5f2a110, R1 9b63d32 (pushed by owner, ls-remote = R1), R2 39cb353 (local, not pushed; strict scan origin/demo/habits..HEAD PASS 0 block 0 warn; owner pushes it before any merge). No agent push or tag; port 8080 never used.
- Check 1 (agents/hooks load, usage hook): worked; usage-log.md written, hooks guard-selftest PASS. Check 2: lint_spec OK; gate card lists no AC/EC ids (F11-2). Check 3: traceability OK 13/13 on pytest, Vitest, Playwright with the F1_AC_n / F1-AC-n convention. Check 4: uv run pytest, npm test, npm run build, npx playwright test all ran in agents' shells, no guard refusal; git commit by developer-agent had no prompt. Check 5: sub-agent costs readable only as the 'delegated' part of the session meter (no 'Sub-agents: n' line in metrics.md, F11-6; usage-log stage rows mix main and delegated). Delegated per call: ba 1.68, architect 1.2 to 3.7, reviewer 1.75 to 2.93, tester 12.18 (broad) and 1.84 (narrow), code-review 1.14 and 1.86, developer 0.5 to 2.6. Check 6 (checkpoints): calls started above the next checkpoint only on the owner's word (design-review at 24, build U-2 at 44, pull-request at 88); checkpoint 60 was crossed inside the tester call (estimate 5-8, real 12.2), F11-16. Check 7: state approve printed the NOT CHECKED warning each time (F7-5 worked); audit entries for every stage; state metrics for every stage. Check 8: discovery impact --since main --to 5f2a110 --brief lists the 16 new/changed files with A for added (F10-3 worked) and advises full rediscovery (3 of 6 facts stale); discovery scan --refresh was NOT run (not exercised).
- Cost: final meter at this point see usage-log.md; about 94 of cap 100 (main about 44, delegated about 50): main-session turns were 45 percent of the run, estimate 30-50 was exceeded 2x because of the spec change (v0.2), three ADR rounds, and the extra gates after spec-change (F11-7).
- Open for the framework session: F11-1 (maker agents without shell, later developer/tester had one), F11-2, F11-6, F11-7, F11-15, F11-17, F11-18, F11-20, F11-21, F11-22.

## addendum after push of R2
- R2 39cb353 pushed by the owner: git ls-remote origin demo/habits = HEAD = 39cb353. Working tree: only the run files and logs untracked.
- Final usage-log (credits, whole turns, stage rows mix main and delegated):
| feature-001 | adr | 1 | 1 | 3.14 | 128 | 12 |
| feature-001 | build | 1 | 2 | 25.00 | 1160 | 103 |
| feature-001 | commit | 1 | 1 | 4.50 | 151 | 15 |
| feature-001 | design-review | 1 | 7 | 22.69 | 945 | 102 |
| feature-001 | plan | 1 | 2 | 6.50 | 215 | 23 |
| feature-001 | pull-request | 1 | 3 | 8.15 | 185 | 18 |
| feature-001 | requirements | 1 | 3 | 5.12 | 231 | 33 |
| feature-001 | review | 1 | 3 | 14.51 | 480 | 54 |
| feature-001 | test | 1 | 1 | 3.66 | 140 | 12 |
| feature-001 | workflow-planning | 1 | 1 | 2.54 | 118 | 12 |
- Credits used: 95.80
- Not in a finished turn yet: 0.75 (session meter 96.55: main 46.64, delegated 49.91, auxiliary 0.00). A turn is still open or its record is not saved; run the command again after it ends.
- Index F11-1..F11-22 all present above. Severity not stated inline for F11-3 to F11-22 where only P3 or P2 appears in the text; P1: none.
