# Framework state

Owner of this file: the framework session. Keep it under 60 lines. Move history to `../archive/` (full step 3 log: `../archive/FRAMEWORK-STATE-2026-12-10-loop1-step3-log.md`).
Updated: 2026-12-10, after commit `faa45f6`. Plan: `../PLAN.md`.

## Where things are
- Framework source: `ServiceForge/ai-sdlc/` (own repo `ServiceForge/`). Kit repo: `ai-sdlc-kit/` (stage scripts, drafts, reviews, handoff).
- ServiceForge branch `framework/loop1-flow1` (from `main` at `df74da0`) is checked out. Commits on it: `a8bacbd` (KADR-006 close-out part), `e4364b8` (KADR-003). Tree clean. `main` is 11 commits ahead of `origin/main`. Nothing pushed.
- No `fw-run1` tag. Tag `fw-run2` (or the next name) after the loop 1 fixes; the product session runs flow 1 on that tag.
- Catalogue of framework problems: `ServiceForge/ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md`.

## Done
- Waves 0 to 4a, discovery stage set and validator (S4b), `discovery-001` run, Wave 9 follow-ups (GD-1, GD-2, GD-3, TL-1, OP-3).
- Step 1: branch `framework/loop1-flow1`. Step 2: kit session can edit `ServiceForge/ai-sdlc`; KADR-006 owner edits applied and committed (`a8bacbd`), including the source `ai-sdlc/hooks/githooks/pre-push`.
- Step 3, delivery stage, committed as `e4364b8`: KADR-003 (accepted), three guides in `stages/delivery/`, five workflows bumped (feature 0.4.0, bug 0.3.0, tech-debt 0.2.0, migration 0.2.0, discovery 0.3.0), `state.json` schema version 2 with `delivery` and `aisdlc.py state delivery`, agent text (GD-7, DL-1, fetch), WF-5 root-path sentence and `status` repo root. Full suite 462 tests OK. Closes WF-1, WF-5, ST-3, DL-1, DL-2, DL-4, DL-5, DL-6 (DL-3 reduced).
- Owner decisions on KADR-003: record commits R1 (before push) and R2 (after); `commit` maker is developer-agent; discovery `commit` stays after `baseline-approval`.

## Next (stop for owner approval between steps)
1. (done, 597925b) Spec change and rework cap, KADR-007.
2. (done, faa45f6) `metrics.md` writer (ST-6), GD-8, KADR-006 leftovers. Full suite 489 tests: 1 failure (installed copy `.claude/agents/orchestrator-agent.md` out of sync after the source edit), fixed with `aisdlc.py init --root .` and `test_s1b.py` 26 OK; no second full run. Owner applied the KADR-006 note and Tests bullet. Commit has 12 files (11 plus the `.claude` copy).
3. (owner chose the defaults 2026-12-10: tag `fw-run2`, scenario SLA tracking, branch `demo/sla-tracking` from `main`, forced spec change in the run, handoff fallback to `sdlc-docs/state/handoff/`. RUN-PLAN-1.md is DRAFT 3: draft 2 had one independent review (4 Major, 8 Minor: scratch-root cap check, `design` stage name, `traceability --feature`, command list, tag wording), all fixed; no second review (one per version, owner decides). Next: owner approves the plan, owner creates the tag `fw-run2`, status READY.) Write `RUN-PLAN-1.md` (skeleton exists) for the feature scenario; then tag and hand over to the product session.

## Step 3 progress (chat 2026-12-10, after "go")
- Draft 3 reviewed once (independent sub-agent): 3 Major, 8 Minor. Fixed in the file (now draft 3 + fixes, status line not yet renamed): cap-check order (needs approve between spec-changes), spec-change timing and `--version 2` and redo of stages, feature number 004, `gh` wording, memory check N 001-003, R2 pushed before merge. Not fixed, minors only: guard-selftest listed twice, push-review metrics timing, "owner-approved" tag on the branch line.
- DONE: owner approved the plan; tag `fw-run2` (annotated) created by the framework session on owner instruction, on `faa45f6`. RUN-PLAN-1.md set to READY; PRODUCT-STATE "Next" updated. Step 3 complete. Next: product session runs flow 1 (new chat in `ServiceForge/`); the framework session waits for FINDINGS-1.md. Nothing pushed; plan and state files in ai-sdlc-kit uncommitted.
- DECIDED by owner: option (a), `demo/sla-tracking` branches from the tag `fw-run2`; plan edited (Inputs and Owner decisions). Waiting for the owner to create the tag. Was: (Major 1): the plan says the checkout must be at `fw-run2` (on `framework/loop1-flow1`) but also says branch `demo/sla-tracking` from `main`. `main` lacks the loop 1 fixes (4 commits behind). Options: (a) branch from the tag: `git switch -c demo/sla-tracking fw-run2`; (b) merge the framework branch into `main` first, then tag. Plan not edited for this until the owner chooses.

## Step 2 progress
- 2a done: design note approved by the owner. ST-6 decision: build the writer `aisdlc.py state metrics <id> --stage S [--tokens-in --tokens-out --files-searched --files-opened --files-changed --index-status --verify]`. Appends a block to `metrics.md` (lock, LF). Time, attempts, rework and gate from `state.json`; unset values written `unavailable`; no schema bump; `--dry-run`. Also update `state-and-audit.md`, `orchestrator-agent.md:86`, catalogue ST-6 row; tests in a new file.
- Open question to owner: is GD-8 (push scan `++ `/`-- ` header bug, P1) in scope for group 4? Not answered yet; check code status in 2c.
- 2b done in working tree, not committed: `state metrics` in `aisdlc.py` and `state.py` (`metrics_entry`), docs (`state-and-audit.md`, `orchestrator-agent.md`), catalogue fix-status row ST-6, class `Metrics` (6 tests) in `test_state.py`. `test_state.py` 113 tests OK. Review v1 (independent sub-agent): 3 Major (unicode digits, stale read before lock, None/missing fields), all fixed in v2; v2 not yet reviewed. Open minors: `--verify` shape and `; ` joiner not validated, `--at` not validated, no header when a hand-made file exists.
- Owner decisions (chat): review v2 of the metrics writer (one review); GD-8 is in scope for group 4.
- Review v2 of the metrics writer: no Major. Open minors (not fixed): `attempts`/`rework_cycles` set to None print "None"; counts over 4300 digits give a clean error; `--at` not normalized (newline can forge a heading, same as `audit_entry`); non-string `started`/`completed` printed as is; non-dict `approval` raises AttributeError (hand-corrupted state only).
- 2c done in working tree, not committed: GD-8 fixed in `push.py` (`in_hunk` in the content loop) with test `test_added_lines_that_look_like_diff_headers_are_scanned_gd8`; two KADR-006 tests added (`test_pushscan_allow_is_protected_kadr006` in test_resolver, `test_scanner_exit_2_blocks_with_exit_1_and_the_message` in test_pre_push_hook); evidence file: GD-3 marked Done, GD-8 row added. Targeted tests OK. GD-8 fix and tests not yet reviewed; full suite not yet run.
- KADR-006 known-limits note NOT written: KADR-006 is accepted, so only the owner edits it (it already has a Known limits paragraph at line 76). Proposed text is in the chat; owner to apply or decline.
- Owner decisions (chat): review GD-8 fix; owner applies the KADR-006 note himself (text suggested in chat); framework session fixes the metrics minors.
- Metrics minors fixed (None/non-string/non-dict fields, `--at` newline, counts capped at 15 digits); `test_state.py` 114 tests OK. GD-8 review: no Major; minor (test comment, missing `++ b/foo` case) fixed; GD-8 test OK. Not yet run: full suite. No commit yet (waiting for the owner's instruction and the KADR-006 owner edit).
- (old) 2c next: group 4 / KADR-006 leftovers (two tests, known-limits note, GD-3 done in evidence file); check GD-8 status in code.

## Step 1 result (2026-12-10)
- KADR-007 accepted and committed as `597925b` on `framework/loop1-flow1` (cap 2 per target stage, `max_rework` in policies.yaml, `--override --by --note`, `state spec-change` with `spec_changes`, schema 3 on first write). Full suite 479 tests OK (1 skipped). Closes WF-2; ST-1 and ST-2 in part. Review: 8 minor code findings, 5 left (see KADR Known limits; dry-run prints a cycle line, no test for a requirements stage override, v1 to v3 jump, override under the cap writes no note).

## Waiting for the owner
- Follow-up, not scheduled: a guard rule for `gh pr create` and `gh pr merge` (ADR-008 change, protected guard files; `guard_shell.py` has no `gh` rule).
- KADR-003 wording: the owner already updated the command form. Nothing else open.
- Not touched: `.github/agents/*.agent.md` are stale copies that `init` does not generate (cleanup if the Copilot route matters).
- Product session write access to `handoff/` is a test for a product session (see PRODUCT-STATE).

## Deferred
See `../PLAN.md` section 5. KADR-006 WARN wording change already applied by the owner.
