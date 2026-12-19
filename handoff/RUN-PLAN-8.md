# Run plan 8: discovery refresh `discovery-003` on ServiceForge (React, SLA) (DRAFT 1)
Written 2026-12-18 from `RUN-PLAN-TEMPLATE.md` and `RUN-PLAN-7.md`. Sections marked (owner) are done by the owner, not by an agent. The cost is approved (owner, 2026-12-18: "approved: cap 150"); the run starts after the owner steps.

## What this run is
The discovery workflow (`discovery.yaml` 0.3.0, 9 stages) on ServiceForge after the three migrations and the SLA feature. It refreshes the baseline: version 2 (`discovery-002`, 224 facts, commit `67395df`, 2026-12-13) describes Java 17, Spring Boot 3 and Angular, which no longer exist on the React branch. The run must prove that: (1) `discovery scan --since` finds the changed code and stale facts after a large change; (2) the refreshed docs and facts describe Java 21, Boot 4 and React, with provenance on every fact; (3) the baseline moves to version 3 through the approval gate. Reuses RUN-PLAN-7 for the worktree, the stop rules and the usage log. This is the second to last model run of the final pass; the candidate LLM pass follows it.

## Premise check
Checked 2026-12-18 (framework session, read-only), ServiceForge repo:
- `main` at `a336290`, tag `fw-final3` at `a336290` (frozen framework for this run). `fw-final` `d92d588` and `fw-final2` `d62de2a` unchanged.
- `final/sla-react` at `5581d34` (= `origin/final/sla-react`), PR #9 open, not merged. It has `fw-final2`, not `fw-final3`.
- Baseline on `main` and on `final/sla-react`: `discovery-version.json` version 1 (`discovery-001`, 199 facts, 2026-12-10).
- Baseline version 2 exists only on `demo/discovery-rescan` at `84c25e5` (`67395df` is in neither `main` nor `final/sla-react` nor `demo/migration-react`).
- Dry run `git merge-tree --write-tree final/sla-react demo/discovery-rescan`: clean (exit 0, tree `33f7d7d`). Nothing was merged.
- `aisdlc.py discovery` has `check, status, scan, approve, baseline, impact, run-commands` (options `--since`, `--refresh`, `--strict`).
- Measured cost of `discovery-002`: 98.77 credits (code-analysis 32.07, build-test-deploy 38.99, the others 1 to 8 each).
Not verified: that `scan --since 67395df` on the React branch runs without error; the facts count after the scan; whether the stage guides in `ai-sdlc/` still mention Angular.

## Inputs
- Worktree: a new branch `final/discovery-003` made from `final/sla-react` (`5581d34`) plus `demo/discovery-rescan` merged `--no-ff` (owner step 2), in the folder `AINativeEng\final-pass\ServiceForge` (the existing worktree) or a second worktree (owner's choice, see open points).
- Framework: `fw-final3` merged into that branch (owner step 3), so the run uses the fixed `aisdlc.py`.
- Baseline to refresh: version 2 (`67395df`, 224 facts). Scan base commit: `67395df`.
- Memory: off for this run (discovery writes facts, not memory records). Say so in the usage log.
- Ports: not 8080. Discovery does not start the app; `run-commands` is not run unless a stage asks, and then on the owner's word.

## Session start checks
`pipeline.py guard-selftest`; `state check`; `aisdlc.py init --check` (INIT OK); `git status` clean; tag `fw-final3` exists; `discovery-version.json` reads version 2; `discovery status` prints a fact count of 224.

## Owner steps before the run (owner)
1. Approve the cost.
2. In the worktree: `git merge --no-ff demo/discovery-rescan` (dry run was clean), commit with the merge message.
3. `git merge --no-ff fw-final3` (framework fix batch). Run `python ai-sdlc/scripts/aisdlc.py init`, then `init --check` (INIT OK), then `migration check-config` (no error; the e2e `.gitignore` warnings F5-18 are fixed or noted).
4. Strict push scan of the outgoing range only at the end (owner publishes; the run does not push).
5. Kit files of this plan committed by the owner.
6. Open the product chat in the worktree folder (guards on) and paste the start prompt below.

## Git steps (owner)
Block 1 only: the branch `final/discovery-003`, the two merges above, a final owner push of the branch and a PR (owner opens it). Tag `fw-run10` is the owner's choice. The framework session never pushes or tags.

## Stages and gates
From `discovery.yaml` 0.3.0 (checked 2026-12-18):
repository-discovery (architect / reviewer), code-analysis (architect / reviewer), architecture-runtime (architect / reviewer), build-test-deploy (architect / reviewer), debt-risk (architect / reviewer), validation (architect / validator-agent), baseline-approval (orchestrator, approval: true), commit (developer, approval: true), push-review (git-push-review-agent). Only baseline-approval and commit are approval gates.

## Events and checks
1. `discovery scan --refresh` (F8-1: on a ledger that already has scan facts the `--refresh` flag is required; `--since` is ignored by scan, F8-2) writes a scan file in `history/` and lists changed and added facts with their files; stale facts come from `discovery impact --since 67395df`. Record the counts (changed files, stale facts, new areas).
2. repository-discovery: `project-overview`, `technology-stack`, `repository-structure` name Java 21, Spring Boot 4.x and React; no fact still says Angular 17 or Java 17 unless marked superseded.
3. code-analysis: `module-inventory` and `api-inventory` list the SLA endpoints and fields from feature-004 (check against the code, not the old docs).
4. `discovery check --strict` after each stage: exit 0, no fact without provenance; list facts without verdict before `validation`.
5. validation: validator-agent writes `confidence-and-gaps.md` and `discovery-report.md`; no fact Human Approved without the owner's name.
6. baseline-approval: the owner approves; `discovery-version.json` becomes version 3 with the new commit, date, workflow `discovery-003`, fact count.
7. The unchanged-code shortcut: facts about files not touched since `67395df` are carried forward (not rediscovered). Record how many were carried and how many were rewritten. This is the cost saving of a refresh over a full rerun.
8. The new `aisdlc.py` behavior (`fw-final3`): `state approve` on a card that is NOT CHECKED prints the WARNING and approves; `spec-change` is not used in this run, so the audit entry is "not exercised".

## Forced events
One, planted by the owner at code-analysis: reject one reviewer-checked document once (rework cycle 1), to check that a discovery stage reopens and its later stages reset. If the owner does not plant it, record "not exercised".

## Pass criteria
- All 9 stages done; `state check discovery-003` STATE OK; `discovery check --strict` exit 0.
- `discovery-version.json`: version 3, workflow `discovery-003`, commit equal to the commit of the run.
- Zero facts in the final files that name Angular as current stack or Java 17 as the runtime.
- Facts count printed; carried-forward count and rewritten count recorded (event 7).
- Credits at or below the cap; the stage rows and sessions totals are both recorded (see the deferred usage-log item).

## Stop rules
Stop and ask: a refused write, a failing guard, port 8080, a commit not named here, a credit checkpoint reached (see "Cost approval"), a fact the agent cannot support with a file and line. At most 3 no-wait checks per long job; no `Start-Sleep`; long jobs detached.

## What to record
Findings go to `FINDINGS-8.md` (id F8-n, severity P1 to P3, stage, evidence), created by the product session on the first finding. State file `PRODUCT-STATE.md` (add a "Run 8" section). Usage log and credits after each stage group and at the end. The framework session records the verdict in `FRAMEWORK-STATE.md`.

## Cost approval (owner)
Estimate 40 to 100 credits (incremental refresh at the low end; a full rerun like `discovery-002` about 99). Proposed cap 150 (1.5 times the upper estimate), checkpoints at 40 (after code-analysis), 75 (after build-test-deploy) and 110, stop line 140 (stop and report, no silent continuation). Reference: `discovery-002` 98.77. Nothing starts until the owner writes "approved: cap <N>".

## Start prompt for the product session
Open the chat in `AINativeEng\final-pass\ServiceForge` (the worktree, branch `final/discovery-003`, guards on). Paste:
```
You are the product session for the ServiceForge discovery refresh (run 8, workflow discovery-003). Read, in this order, and nothing else until I ask:
1. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/RUN-PLAN-8.md
2. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/PROMPT-product.md (the Rules list only)
Rules: the Rules of PROMPT-product.md apply, with these changes. The findings file is FINDINGS-8.md in the kit handoff folder (if that path is refused, write sdlc-docs/state/handoff/FINDINGS-8.md and tell me). The state file is PRODUCT-STATE.md (add a "Run 8" section). Credit cap for the whole run is 150 (approved by me, "approved: cap 150"): after each stage group run `python ai-sdlc/scripts/pipeline.py usage-log`, write the running total in PRODUCT-STATE.md, and stop at the checkpoints (40, 75, 110) and the stop line (140) named in the plan. Record both totals the usage log shows (stage rows and sessions). Memory is off. Do not run the application or `discovery run-commands` unless a stage asks and I say so. Do not read demo/sla-tracking, exp/memory-arch or the old discovery-002 branch. Do not start before I say go.
First reply: run the "Session start checks" of the plan and report the results in 6 lines. Wait for my go.
```

## Known issues the run should not report as new
F5-9, F5-18 (config warnings), F7-1 only if memory were on (it is off), the usage-log total mismatch (128.35 against 127.88 in run 7), RV-30..32 (product follow-ups).

## Open points (owner)
1. Cap: 150 as proposed, or another number.
2. Branch: `final/discovery-003` in the existing worktree (proposed) or a second worktree. The existing one still holds PR #9; a new branch from `5581d34` leaves the PR untouched.
3. Do the two merges (baseline v2, `fw-final3`) go onto the new branch, as proposed, or does the run start from a clean `main` plus a copy of the code? The proposal keeps the code the discovery describes (React, SLA) and the fixed tool.
4. Forced event: plant the rejection at code-analysis, yes or no.

## Owner decisions (2026-12-18)
- Cost approved: "approved: cap 150" (checkpoints 40, 75, 110; stop line 140).
- Open points 2 to 4 (branch and worktree, merges onto the new branch, forced event): proposals stand unless the owner says otherwise before the run starts.
