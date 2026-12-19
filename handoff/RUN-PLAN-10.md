# Run plan 10: measuring discovery refresh `discovery-004` on ServiceForge (React, SLA) (DRAFT 1)
Written 2026-12-19 from `RUN-PLAN-TEMPLATE.md` and `RUN-PLAN-8.md`. Sections marked (owner) are done by the owner, not by an agent. NOTHING STARTS until the owner writes "approved: cap <N>" (see "Cost approval").

## What this run is
A repeat of run 8 (`discovery-003`) with the same input and the framework built after it (F8-7, F8-3, F8-8, F9-1: tags `fw-final4` to `fw-final6`). The run answers one question: did `impact --brief`, the carry list and the refresh paragraph in `repository-discovery.md` change the cost or the quality of a refresh? It reports numbers next to run 8's. It does not claim a saving: one run per arm cannot separate an effect from the variance of the model.
Same baseline range as run 8: version 2 (`discovery-002`, 224 facts, commit `67395df`), scan base `67395df`, on a copy of the branch made at `1434933` (the state before run 8 wrote anything). The owner confirmed the baseline: "v2" (2026-12-19).
Workflow id `discovery-004` (not `discovery-003`, so the two runs never share an id).

## Premise check
Checked 2026-12-19 (framework session, read-only), ServiceForge repo:
- `1434933` exists ("Merge fw-final3 (fix batch after run 7)"); it is contained only in `final/discovery-003` and `origin/final/discovery-003`. `discovery-version.json` at `1434933`: version 2, commit `67395df`, workflow `discovery-002`, 224 facts.
- `main` at `bfe565b`, tag `fw-final6` at `bfe565b` (pushed by the owner). Merge-base of `1434933` and `fw-final6` is `a336290` (= `fw-final3`), so the merge brings in only the framework commits of `fw-final4` to `fw-final6`. Dry run `git merge-tree --write-tree 1434933 fw-final6`: clean (exit 0).
- Baseline v3 (`055f92a`, run 8) is NOT used: since `055f92a` the branch has 7 commits and 9 files, all `sdlc-docs`, no product code, so a refresh from it would find nothing to refresh.
- Since `67395df` the worktree branch has 52 commits, 375 files (product code: frontend 51, backend 42). Run 8 measured, after its maker finished, 105 changed files and 96 stale facts (61 old, ratio 0.508, advice "full rediscovery").
- Run 8 per-stage credits, re-read with the fw-final6 usage-log rule (session `sess_f652f998`, 17 turns, total 147.69; the sum up to `commit` is 146.21, the run 8 report's turn sum):

| Stage | Run 8 credits | Turns | Cumulative |
|---|---:|---:|---:|
| (turn before the first stage) | 0.36 | 1 | 0.36 |
| repository-discovery | 60.49 | 4 | 60.85 |
| code-analysis | 20.57 | 2 | 81.42 |
| architecture-runtime + build-test-deploy | 22.46 | 4 | 103.88 |
| debt-risk | 12.16 | 1 | 116.04 |
| validation | 22.22 | 1 | 138.26 |
| baseline-approval | 4.93 | 1 | 143.19 |
| commit | 3.02 | 1 | 146.21 |
| (after push-review) | 1.47 | 2 | 147.68 |

  Run 8's `build-test-deploy` window was zero length (started and done in the same second, F8-11), so it has no row of its own: its turns are inside architecture-runtime's 22.46. The two stages are compared together or not at all.
- Run 8 facts: 224 before, 337 after (113 new, 112 superseded). Three carried facts were wrong: F-0072, F-0073 (Major, RV-1), F-0204 (Human Approved, "13 test files", there are 35).
Not verified: that `impact --brief` on this branch prints the expected 105 changed files (the 105 was counted after run 8's maker had written files); how many facts `fresh_skipped` and `unresolved_commit` will show; that the new worktree has what `run-commands` needs (see open point 2).

## Inputs
- New worktree and branch `final/discovery-004` made from `1434933` (owner step 2), folder `AINativeEng\final-pass\ServiceForge-r10`. A new folder also means Kiro has no older session for it, so `usage-log` by hand cannot read another run's session.
- Framework: `fw-final6` merged into the branch (owner step 3).
- Baseline to refresh: version 2 (`67395df`, 224 facts). Scan base commit: `67395df`.
- Memory: off (discovery writes facts, not memory records). Say so in the usage log.
- Ports: not 8080. `discovery run-commands` only as open point 2 says.

## Session start checks
`pipeline.py guard-selftest`; `aisdlc.py state check <workflow>` (`pipeline.py state check` is not a command, F10-5); `aisdlc.py init --check` (INIT OK); `git status` clean; tag `fw-final6` exists and `git merge-base --is-ancestor fw-final6 HEAD` succeeds; `sdlc-docs/knowledge/discovery/discovery-version.json` reads version 2; `discovery status` prints 224 facts; `pipeline.py usage-log --session <your own id>` runs and the header has one `Credits used` line (the check that the new log is installed). Run `discovery` commands detached with stdin redirected (F8-12).

## Owner steps before the run (owner)
1. Approve the cost.
2. From the ServiceForge main checkout: `git worktree add -b final/discovery-004 C:\Users\RajagopalAeruva\RajaHome\workspace\AINativeEng\final-pass\ServiceForge-r10 1434933`.
3. In the new worktree: `git merge --no-ff fw-final6`; `python ai-sdlc/scripts/aisdlc.py init` (0 written expected), `init --check` (INIT OK), `stages --check` (OK), `migration check-config` (no error). Then `discovery status` must read 224 facts and version 2.
4. Kit files of this plan committed by the owner.
5. Open the product chat in the new worktree folder (guards on) and paste the start prompt below.
6. After the run: the owner pushes `final/discovery-004` (the run does not push).

## Git steps (owner)
Block 1 only: the worktree, the merge above, a final push of the branch. No PR is needed (a measurement branch). Tag is the owner's choice. The framework session never pushes or tags.

## Stages and gates
From `discovery.yaml` 0.3.0 (same as run 8): repository-discovery, code-analysis, architecture-runtime, build-test-deploy, debt-risk (maker architect, reviewer), validation (validator-agent), baseline-approval (orchestrator, approval), commit (developer, approval), push-review (git-push-review-agent). Check `stages --check` shows the same list on the day.

## Events and checks
1. Before `repository-discovery`: `discovery scan --refresh` (F8-1; `--since` is ignored by scan, F8-2), then `discovery impact --since 67395df --brief --out sdlc-docs/refresh-brief.md`. Record the header line: changed files, stale facts, ratio, `carry`, `fresh_skipped`, `unresolved_commit`, and the facts scan counts (F8-2: the scan now lists paths).
2. The orchestrator gives the brief to the maker. Record whether the maker used the carry list (by file), not an id range.
3. After `repository-discovery`: record facts carried unchanged, restated, superseded, and new. Compare with run 8 (113 new, 112 superseded).
4. Wrong carried facts: check F-0072, F-0073 and F-0204 (or the facts that now cover them) against the code. Record right or wrong.
5. A stale `Human Approved` fact must be listed in the stage report for the owner, not rewritten by the maker (rule added in `repository-discovery.md`). v2 has 3 Human Approved facts. Record which were stale and what the maker did.
6. F8-5: the scan test-file count for `frontend` is not 0 (7 `*.test.ts(x)` files). Record the number.
7. `discovery check --strict` after each stage: exit 0, no fact without provenance.
8. Per-stage credits by hand, at the end of each stage, with `pipeline.py usage-log --session <own id>`: copy the stage row and the Total row into `PRODUCT-STATE.md` (Run 10 section). The header total and the Total row must agree; if not, report it as a finding.
9. baseline-approval: the owner approves; `discovery-version.json` becomes version 3 with commit, date, workflow `discovery-004`, fact count. Run `discovery baseline` and `state approve` detached (F8-12).
10. Final: fill the comparison table (stage, run 8, run 10, difference) in `FINDINGS-10.md`.

## Forced events
None. Run 8 planted none either (not exercised); a rejection would add cost and spoil the comparison.

## Pass criteria
- All 9 stages done; `state check discovery-004` STATE OK; `discovery check --strict` exit 0.
- `discovery-version.json`: version 3, workflow `discovery-004`, commit equal to the commit of the run.
- Zero facts in the final files that name Angular as current stack or Java 17 as the runtime.
- Recorded: stale and carry counts (event 1), carried, restated, superseded and new counts (event 3), the right/wrong verdict on the three run 8 facts (event 4), per-stage credits and the Total row (event 8).
- Credits at or below the cap.
- Not a pass criterion: that the run costs less than run 8. The report gives the figures and the difference; it does not decide that the build saved credits.

## Stop rules
Stop and ask: a refused write, a failing guard, port 8080, a commit not named here, a credit checkpoint reached (see "Cost approval"), a fact the agent cannot support with a file and line. At most 3 no-wait checks per long job; no `Start-Sleep`; long jobs detached with stdin redirected (F8-12): a foreground exit -1 is checked in the files (`discovery-version.json`, `history/<n>/facts.jsonl`, the stage status in the state file) before it is reported as a failure.

## What to record
Findings go to `FINDINGS-10.md` in the kit handoff folder (id F10-n, severity P1 to P3, stage, evidence), created by the product session on the first finding. State file `PRODUCT-STATE.md` (add a "Run 10" section). The framework session records the verdict in `FRAMEWORK-STATE.md`.

## Cost approval (owner)
Estimate 100 to 150 credits. There is no direct basis for the low end: it assumes `repository-discovery` and `code-analysis` (81.42 in run 8) fall by about half. The high end is run 8 itself (147.69 for the session): if the build saved nothing the run costs about that. Proposed cap 160, stop line 150 (stop and report, no silent continuation), checkpoints at 60 (after repository-discovery; run 8: 60.85), 105 (after build-test-deploy; run 8: 103.88) and 140 (run 8 reached 138.26 after validation). At each checkpoint the session stops, reports the running total next to run 8's and waits for the owner's "continue". Reference: `discovery-003` 147.69, `discovery-002` 98.77. Nothing starts until the owner writes "approved: cap <N>".

## Start prompt for the product session
Open the chat in `AINativeEng\final-pass\ServiceForge-r10` (the new worktree, branch `final/discovery-004`, guards on). Paste:
```
You are the product session for the ServiceForge measuring discovery refresh (run 10, workflow discovery-004). Read, in this order, and nothing else until I ask:
1. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/RUN-PLAN-10.md
2. ../../codebase/ServiceForge-AI-SDLC/ai-sdlc-kit/handoff/PROMPT-product.md (the Rules list only)
Rules: the Rules of PROMPT-product.md apply, with these changes. The findings file is FINDINGS-10.md in the kit handoff folder (if that path is refused, write sdlc-docs/state/handoff/FINDINGS-10.md and tell me). The state file is PRODUCT-STATE.md (add a "Run 10" section). The credit cap for the whole run is the number I approve in writing ("approved: cap <N>"); stop at each checkpoint and at the stop line named in the plan and wait for my "continue". Take per-stage credits by hand at the end of each stage with `python ai-sdlc/scripts/pipeline.py usage-log --session <your own session id>` (your id is in your own session header; if you cannot find it, say so and use the default), and copy the stage row and the Total row into PRODUCT-STATE.md. Run discovery commands and `state approve` detached with stdin redirected. Memory is off. Do not run the application or `discovery run-commands` unless the plan's open point 2 says so and I say go. Do not read demo/sla-tracking, exp/memory-arch, final/discovery-003 or the old discovery-002 branch. Do not start before I say go.
First reply: run the "Session start checks" of the plan and report the results in 7 lines. Wait for my go.
```

## Known issues the run should not report as new
F5-9, F5-18 (config warnings), F8-12 (foreground hang), F8-11 fixed (metrics refuses a stage that has not started: a refusal here is correct), F9-2, RV-30..32 (product follow-ups).

## Open points (owner)
1. Cap: 160 as proposed, or another number. Estimate 100 to 150, a guess.
2. `run-commands` (build-test-deploy): the new worktree has no installed packages. (a) Proposed: do not run it; build-test-deploy is then written from files only and excluded from the comparison (run 8's pair with architecture-runtime is 22.46 and includes the commands, so it is not comparable either way). (b) Run it after the owner installs the packages (`npm ci` in `frontend` and `e2e`), on the owner's word by command name; it adds time and credits that run 8 also had, and the e2e suite starts the app on 18080 and 4200 (F8-10).
3. Worktree: a second folder `ServiceForge-r10` (proposed, leaves PR #9 and the run 8 branch untouched) or reuse the existing one (this needs a branch switch there, which I do not do).
4. Workflow id `discovery-004` as proposed.

## Owner decisions (2026-12-19)
- Baseline: v2 (`67395df`), on a copy of the branch at `1434933`.
- Open point 1, cap: 160 (stop line 150, checkpoints 60, 105, 140 as proposed). Cost APPROVED in writing by the owner, 2026-12-19: "approved: cap 160". The run starts after the owner steps.
- Open point 2: (a). `run-commands` is NOT run; `build-test-deploy` is written from files only and left out of the comparison.
- Open point 3: second folder `AINativeEng\final-pass\ServiceForge-r10`.
- Open point 4: `discovery-004`, recommended by the framework session: a second `discovery-003` on another branch would collide in `sdlc-docs/state/workflows/discovery-003/` if the branches are ever merged, and the usage-log and findings tables key on the workflow id. Owner left the choice to the framework session.
