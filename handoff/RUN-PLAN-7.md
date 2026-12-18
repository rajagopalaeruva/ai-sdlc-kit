# Run plan 7: SLA tracking feature on ServiceForge (React), branch final/sla-react (DRAFT 1)

Written 2026-12-17 from `RUN-PLAN-6.md` and `RUN-PLAN-TEMPLATE.md`. Sections marked (owner) are done by the owner, not by an agent. Credit cap for the whole run: 120 (owner, 2026-12-17; estimate 50 to 80). The cap is NOT yet approved as a cost: no run starts before the owner approves it (see "Cost approval").

## What this run is
The feature workflow (`feature.yaml` 0.5.0) on ServiceForge itself, project type `brownfield`, on the migrated React stack, with the frozen framework `fw-final2` (`d62de2a`). One feature, "Feature 4: SLA tracking for jobs" (backend and React frontend; text in `SLA-SPEC-DRAFT.md`, as corrected by the owner). It is the last full feature run of the final pass. It checks three things no earlier run checked together: the F6 fixes on a real product (traceability finds the React tests; `approve` refuses a NOT READY card; spec status warning), the forced `spec-change` event with the rework cap, and the brief as the default memory injection. It measures the credits of one real feature with one forced change.

## Premise check
Checked 2026-12-17 (framework session, read-only unless stated):
- Worktree `...\AINativeEng\final-pass\ServiceForge`, branch `final/sla-react`, HEAD `1340eb2` = merge of `fw-final2` (`d62de2a`) into `0900fdb` (`--no-ff`, dry run clean, 11 files, +270 -16). Tree clean. Not pushed.
- `aisdlc.py init --check` INIT OK (73 files); `stages --check` OK; `migration check-config` CONFIG OK, no warnings.
- Python suite in the worktree: 782 tests, OK, 1 skipped, 319 s.
- Traceability finder (`_test_files`) returns 36 files on the worktree, including the 5 React tests under `frontend/src` (3 `*.test.tsx`, 2 `*.test.ts`) and `e2e/*.spec.ts`. The full command with a feature id was not run (it needs the feature).
- `next_id.py adr` returns ADR-025 (it sees ADR-024 on `demo/tech-jobs-paging`); existing workflows on the branch: bug-001 to 004, discovery-001, feature-001 to 003, migration-001 to 003, so the new workflow id is `feature-004`.
- `project.yaml` `validation_commands`: `backend-tests` (`mvn -B test`, no `-q`), `frontend-build`, `frontend-unit-tests` (`npx vitest run`), `e2e-playwright`.
- `KADR-007`: cap 2 per target stage; `state spec-change` exists, targets `requirements` and sets every later stage to `pending` with its approval reset (it does not reset only the dependent stages; known limit).
Not verified: `frontend/node_modules` is absent in the worktree (owner step 2); the e2e Playwright ports and whether they use 8080 (owner step 3); that the memory store in the worktree is present or absent (the session start check reports it); `push-review` on this branch.

## Inputs
- Spec text: the block in `SLA-SPEC-DRAFT.md` after the owner's corrections, pasted by the owner in the first chat message. The `requirements` stage writes it to `spec.md`.
- Base: `final/sla-react` at `1340eb2`.
- Ports: never 8080. Backend runs, if any, use a free port named by the owner.
- Branches the run must not read: `demo/sla-tracking`, `exp/memory-arch` (the memory experiment designed this feature), and any other `demo/*` branch except as already merged. The agents work only in the worktree.
- Memory: brief is the default injection format; the memory block is whatever the store gives. No change to the store during the run.

## Session start checks
In the worktree: `python ai-sdlc/scripts/pipeline.py guard-selftest` (all PASS); `python ai-sdlc/scripts/aisdlc.py init --check` (INIT OK); `migration check-config` (CONFIG OK); `git status` (clean); `git log -1` shows `1340eb2` and the merge parent `d62de2a` (`fw-final2`); report whether `sdlc-docs/memory` has a store file. Any difference: stop and report.

## Owner steps before the run (owner)
1. Approve the cost (see "Cost approval"). `SLA-SPEC-DRAFT.md` accepted as written (owner, 2026-12-17: "fine"); the text block is pasted unchanged.
2. In the worktree: `npm ci` in `frontend` (and in `e2e` if the e2e command is to run); `mvn -B test` once by hand is optional. Nothing is committed by these steps (`node_modules` is ignored).
3. e2e rule (owner, 2026-12-17): `e2e-playwright` is NOT part of the `test` stage; the owner runs it by hand at the end (ports not 8080) and tells the framework session the result.
4. Kit files of this plan committed by the owner.
5. Open the product chat in the worktree folder (guards on) and paste the start prompt below.

## Git steps (owner)
After `commit` and `push-review`: the owner pushes `final/sla-react` (agents may not push, merge or tag). The `pull-request` stage writes the text only; the owner opens or does not open a real pull request. Push-scan false positives go in `.pushscan-allow` only with the owner's review; never `--no-verify`.

## Stages and gates
Workflow `feature.yaml` 0.5.0: requirements (gate, checker reviewer-agent), user-stories (conditional; execute here, the feature changes user-facing behaviour; skip with a note only on the owner's word), workflow-planning (gate), adr, design-review (gate), plan (gate), build, test (gate), review (gate), commit (gate), push-review, pull-request (gate). The orchestrator runs `state init feature 4 --slug sla-tracking` and `state set-plan feature-004 --project-type brownfield` first. After each approved gate the product session runs `python ai-sdlc/scripts/pipeline.py usage-log` and writes the running total in `PRODUCT-STATE.md`.

## Events and checks
1. `state init`, `set-plan`; `state check` prints STATE OK. First ADR number is whatever `next_id.py adr` prints (expected ADR-025).
2. `requirements`: `spec.md` has the acceptance criteria of the pasted text (priorities, due-time rules, five states, invalid priority, frontend badge and form). `state approve` leaves the spec Status approved or prints the new warning (F6-1).
3. `adr`: at least one ADR for how business time and the derived state are computed, in the project's decisions folder, consistent with ADR-004, ADR-016 and ADR-017; `design-review` rows resolved.
4. `plan`: tasks for backend, frontend, tests; gate approved.
5. FORCED EVENT, after the `plan` gate is approved and before `build` starts (see below).
6. `build` and `test`: backend tests for each priority, a P2 crossing a weekend, a P3 created on a weekend, the five states, invalid priority, `closedAt`; frontend tests for the badge and the form. `validation_commands` run and print totals with counts. `pipeline.py traceability --feature 4` finds the React tests (this is the F6-5a check on the real product). The test gate card is READY; `state approve` is not given `--accept-not-ready` unless the owner names a reason.
7. `review`: findings use `RV-n` ids (F6-6 fix); the card counts them. `commit` (owner's word), `push-review` (scan of the range), `pull-request` text.
8. At the end: `state check` STATE OK (the memory warning may print: record it, do not fix it); `pipeline.py usage-log`, `state credits feature-004`; `pipeline.py candidates` (free); the owner reads the credit total.

## Forced event: spec change after the plan stage
When: after the owner approves the `plan` gate and the product session has written the running total, the owner says in chat: "Spec change 1.1: the AT_RISK threshold changes from 25 percent to 50 percent of the SLA window." The product session does not decide to change the spec itself.
What the orchestrator must do: run `python ai-sdlc/scripts/aisdlc.py state spec-change feature-004 --version 1.1 --reason "AT_RISK threshold 25 to 50 percent" --requested-by <owner name> --root .`. The BA (the `requirements` maker) edits `spec.md` and bumps its version; no other agent edits the spec.
What the framework must record (checks, in this order):
1. The command prints "cycle 1 of 2 for stage requirements" and exits 0.
2. `state.json` has `schema_version` 3 and one `spec_changes` entry with version `1.1`, the reason, the requester, a time, `from_stage` `build`, and `cycle` 1.
3. `requirements` is `in_progress` with `rework_cycles` 1; every later stage is `pending` with its approval reset (KADR-007: all later stages, not only the dependent ones). `audit.md` has an entry for the change.
4. Stages are redone in order. Expected repeat work: `requirements` (BA edit and approval), `workflow-planning`, `adr` and `design-review` (the ADR text must name the new threshold; the old ADR is edited or superseded, not left stale), `plan` (task text and test boundaries). `user-stories` is skipped again with a fresh note only if it was skipped before; here it is redone or skipped on the owner's word.
5. The changed rule appears in `spec.md`, the ADR, `plan.md` and, later, the tests (boundary at 50 percent). The old value 25 does not survive in any of them (a grep by the owner at the `test` gate).
6. `metrics.md` shows one block per redone stage with rework cycles 1 for `requirements`; `state check` is STATE OK after the redo.
Rework cap of 2: the first change is cycle 1 of 2. A second change would be cycle 2 of 2 and a third is refused by the command (covered by `test_state.py`; not tried in the run, to save credits). If a gate failure sends the run back to `requirements` or another stage a second time, the counter must show it; at a refusal the product session stops, writes the root cause and options, and asks the owner. `--override` is used only on the owner's named word.
If the framework does not reopen the stages, does not write `spec_changes`, or lets a later stage keep an approval: P1 finding, stop, the owner decides.
Cost note: because `spec-change` resets every later stage, the redo of the planning and design stages is part of the cost. This is inside the 50 to 80 estimate only if the redo stays small; the plan gate total is the first checkpoint (see stop rules).

## Pass criteria
- All stages `done` (or `skipped` with a note for `user-stories` on the owner's word); `state check` STATE OK.
- `spec.md` (with version 1.1 after the change), `plan.md`, at least one ADR, `audit.md`, `metrics.md` exist in `feature-004`; `metrics.md` has one block per done stage.
- Forced event: checks 1 to 6 above all hold.
- `validation_commands` run (backend, frontend build, frontend unit tests) with 0 failures and counts printed; new tests cover the items in event 6; `traceability` shows every spec ID with a tagged test and no waiver.
- The test and review gate cards are READY without `--accept-not-ready`.
- No guard bypass, no agent push, merge or tag, no port 8080, no read of the excluded branches.
- Total credits 120 or less (from `pipeline.py usage-log`).
- Every unexpected event has a finding in `FINDINGS-7.md`; none is a new P1.

## Stop rules
- Cumulative credits above 120 at any point: stop, report the stage table, wait for the owner.
- Checkpoints (owner accepted, 2026-12-17): above 35 at the `plan` gate, or above 75 after the redo that follows the spec change: stop and report before going on.
- A refused write to a framework file, a failing guard, a rework past the cap, a test gate card that is NOT READY, or a stage that needs a commit not named here: stop and ask.
- At most 3 no-wait checks per long job; no `Start-Sleep`; long jobs detached with output to a file.

## Cost approval (owner)
Estimate 50 to 80 credits (owner's estimate; run 6 on a small standard-library project cost about 46 including the stages skipped by decision, and this run adds a larger codebase, a frontend, and a redo after the spec change). Cap 120. Reference figures: pilot run of the memory experiment, one architect turn about 10 credits; run 6 stage rows 39.25. Nothing starts until the owner writes "approved: cap 120".

## What to record
Findings go to `FINDINGS-7.md` in the kit handoff folder, as they happen (id F7-n, severity P1 to P3, stage, evidence); the file is created by the product session on the first finding. The state file is `PRODUCT-STATE.md` (add a "Run 7" section). Usage log and credits after each approved gate and at the end. The framework session records the decision (pass or fail, owner's call) in `FRAMEWORK-STATE.md`.

## Known issues the run should not report as new
- F6-2, F6-3, F6-4 (P3, deferred with `init --new`): no decisions-folder bootstrap (not relevant here, the folder exists), `next_id.py` counting across branches (here it gives ADR-025 because of ADR-024 on another branch; that is the documented behaviour), `stage-done` moving to the next stage at once.
- The Stop hook may not run in this client (sync.log last written 2026-12-13): a missing memory sync is not a finding of this run.
- `spec-change` resets every later stage, including approved ones (KADR-007 known limit).
- Usage-log shows no run total line and its per-stage table can differ from the running notes; use the sum of the stage rows and the latest session figure, as in run 6.

## Deferred (not in this run)
The usage-log credit split in `usage-log.md`; a sub-agent cost demo; `aisdlc.py init --new`; the `guard-selftest` message for a missing Copilot hook file. Then, in this order after the run: `discovery-003`, then the candidate LLM pass.

## Start prompt for the product session
Open the chat in `AINativeEng\final-pass\ServiceForge` (the worktree, branch `final/sla-react`, guards on). Paste:

```
You are the product session for the ServiceForge SLA feature run (run 7). Read, in this order, and nothing else until I ask:
1. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/RUN-PLAN-7.md
2. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/PROMPT-product.md (the Rules list only)

Rules: the Rules of PROMPT-product.md apply, with these changes. The findings file is FINDINGS-7.md in the kit handoff folder (if that path is refused, write sdlc-docs/state/handoff/FINDINGS-7.md and tell me). The state file is PRODUCT-STATE.md (add a "Run 7" section). Credit cap for the whole run is 120: after each approved gate run `python ai-sdlc/scripts/pipeline.py usage-log`, write the running total in PRODUCT-STATE.md and stop at the checkpoints and the cap named in the plan. Do not read demo/sla-tracking or exp/memory-arch. Do not start before I say go.

First reply: run the "Session start checks" of the plan and report the results in 6 lines. Wait for my go.
```
